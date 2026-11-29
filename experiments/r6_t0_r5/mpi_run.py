"""Distributed G48 synthetic saddle solve using MPI row ownership."""
import os
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[key]="1"
from math import sqrt,hypot
from pathlib import Path
from mpi4py import MPI
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
import numpy as np
import resource
import json
import sys
import time

C=json.loads(Path(__file__).with_name("mpi_contract.json").read_text())


def shard(K,rhs,size):
    starts=np.linspace(0,K.shape[0],size+1,dtype=int)
    # Positive Jacobi congruence scale. Multiplier and gauge rows have zero diagonal.
    diagonal=abs(K.diagonal())
    row=np.sqrt(np.asarray(K.power(2).sum(axis=1)).ravel())
    scale=1/np.sqrt(np.where(diagonal>1.e-8,diagonal,np.maximum(row,1.e-8)))
    return [(starts,K[a:b],rhs[a:b],scale[a:b]) for a,b in zip(starts,starts[1:])]


class Owned:
    def __init__(self,comm,starts,rows):
        self.comm=comm
        self.rank=comm.Get_rank()
        self.start,self.end=starts[self.rank:self.rank+2]
        self.n=self.end-self.start
        self.rows=rows
        ghosts=np.unique(rows.indices[(rows.indices<self.start)|(rows.indices>=self.end)])
        needs=[ghosts[(ghosts>=a)&(ghosts<b)] for a,b in zip(starts,starts[1:])]
        self.sends=[x-self.start for x in comm.alltoall(needs)]
        self.receives=[np.zeros(len(x)) for x in needs]
        self.offsets=self.n+np.r_[0,np.cumsum([len(x) for x in needs])]
        self.storage=np.empty(self.offsets[-1])
        order=np.r_[np.arange(self.start,self.end),ghosts].astype(int)
        inverse={global_id:i for i,global_id in enumerate(order)}
        positions=np.array([inverse[i] for i in rows.indices],dtype=np.int32)
        self.matrix=sp.csr_matrix((rows.data,positions,rows.indptr),shape=(self.n,len(order)))
        self.exchanges=0

    def dot(self,a,b):
        return self.comm.allreduce(float(a@b),op=MPI.SUM)

    def norm(self,a):
        return sqrt(self.dot(a,a))

    def action(self,x):
        self.storage[:self.n]=x
        requests=[]
        sent=[]
        for rank,idx in enumerate(self.sends):
            if len(self.receives[rank]):
                requests.append(self.comm.Irecv(self.receives[rank],source=rank,tag=2))
            if len(idx):
                payload=np.ascontiguousarray(x[idx])
                sent.append(payload)
                requests.append(self.comm.Isend(payload,dest=rank,tag=2))
        MPI.Request.Waitall(requests)
        for i,values in enumerate(self.receives):
            self.storage[self.offsets[i]:self.offsets[i+1]]=values
        self.exchanges+=1
        return self.matrix@self.storage


def solve(owned,rhs,scale):
    # MINRES on the symmetric Jacobi congruence. Lanczos + Givens recurrences
    # follow Paige & Saunders (1975), with exact global stopping residual.
    def A(z):
        return scale*owned.action(scale*z)
    r_old=np.zeros_like(rhs)
    r=scale*rhs
    beta=owned.norm(r)
    b=beta
    prev_beta=1.
    cs,sn=-1.,0.
    dbar,eps=0.,0.
    w_old=w=np.zeros_like(rhs)
    solution=np.zeros_like(rhs)
    rhs_norm=owned.norm(rhs)
    max_steps=C["max_iterations"]
    for i in range(1,max_steps+1):
        v=r/beta
        new=A(v)-(beta/prev_beta)*r_old
        alpha=owned.dot(v,new)
        new-=alpha*v
        r_old,r=r,new
        prev_beta,beta=beta,owned.norm(r)
        delta=cs*dbar+sn*alpha
        gamma_bar=sn*dbar-cs*alpha
        next_eps=sn*beta
        dbar=-cs*beta
        gamma=hypot(gamma_bar,beta)
        if gamma==0:
            raise ValueError("KRYLOV_BREAKDOWN")
        cs,sn=gamma_bar/gamma,beta/gamma
        direction=(v-eps*w_old-delta*w)/gamma
        w_old,w=w,direction
        eps=next_eps
        solution+=cs*b*w
        b=sn*b
        if i%20==0 or beta<=1e-15 or i==max_steps:
            x=scale*solution
            residual=owned.norm(owned.action(x)-rhs)/rhs_norm
            if residual<=C["iteration_stop_working"] or beta<=1e-15 or i==max_steps:
                return x,i,residual


def main(root,output):
    admission=json.loads((root/"gate.json").read_text())
    if not admission["mpi_admitted"]:
        raise ValueError("FROZEN_MPI_GATE")
    comm=MPI.COMM_WORLD
    rank,size=comm.Get_rank(),comm.Get_size()
    if size not in C["ranks"]:
        raise ValueError("RANK_LIMIT")
    logical=sorted(os.sched_getaffinity(0))
    if len(logical)<size:
        raise ValueError("CORE_AFFINITY")
    os.sched_setaffinity(0,{logical[rank]})
    _,hard=resource.getrlimit(resource.RLIMIT_AS)
    limit=3*2**30
    resource.setrlimit(resource.RLIMIT_AS,(min(limit,hard) if hard>0 else limit,hard))
    pieces=None
    if rank==0:
        f=np.load(root/"mpi_fixture.npz")
        K=sp.csr_matrix((f["data"],f["indices"],f["indptr"]),shape=tuple(f["shape"]))
        rhs=f["rhs"]
        pieces=shard(K,rhs,size)
        oracle=spsolve(K,rhs)
    starts,rows,local_rhs,scale=comm.scatter(pieces,root=0)
    owned=Owned(comm,starts,rows)
    vector=np.sin(np.arange(owned.start,owned.end)+.73)
    actual=comm.gather(owned.action(vector),root=0)
    start=time.monotonic()
    local_x,iters,residual=solve(owned,local_rhs,scale)
    elapsed=time.monotonic()-start
    x=comm.gather(local_x,root=0)
    ownership=comm.gather([int(owned.start),int(owned.end),int(owned.offsets[-1]-owned.n)],root=0)
    if rank==0:
        y=np.concatenate(actual)
        reference=K@np.sin(np.arange(K.shape[0])+.73)
        error=np.linalg.norm(y-reference)/np.linalg.norm(reference)
        sol_error=np.linalg.norm(np.concatenate(x)-oracle)/np.linalg.norm(oracle)
        passing=(max(residual,error)<=C["tolerance_original_relative"]
                 and sol_error<=C["solution_relative_to_serial_direct"])
        with output.open("x") as h:
            json.dump(dict(ranks=size,ownership=ownership,action_relative=error,original_relative=residual,
                           direct_solution_relative=sol_error,iterations=iters,seconds=elapsed,
                           halo_calls=owned.exchanges,passed=bool(passing),MPI=MPI.Get_library_version()),h,indent=2)


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
