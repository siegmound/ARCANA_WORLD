"""Distributed cell/face assembly of the S4 manufactured operator."""
import os
for key in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","BLIS_NUM_THREADS"):
    os.environ[key]="1"
from r6env import CON,Path,save
from amr import amr
from manufactured import local
from g48_sparse import restrictions,local_lift
from mpi_run import Owned,solve
from mpi4py import MPI
from scipy import sparse as sp
import numpy as np
import resource
import json
import sys
import time


def audit_ids(objects,expected,comm):
    counts=np.bincount(objects,minlength=expected)
    total=np.empty(expected,np.int64)
    comm.Allreduce(counts,total,op=MPI.SUM)
    if not np.all(total==1):
        raise ValueError("MISSING_OR_DUPLICATE_OWNER")


def route(entries,starts,comm):
    """One row owner for each entry, deterministic source/cell order per rank."""
    destinations=[[] for _ in range(comm.size)]
    for row,col,val in entries:
        ranks=np.searchsorted(starts[1:],row,side="right")
        for rank in np.unique(ranks):
            take=ranks==rank
            destinations[rank].append((row[take],col[take],val[take]))
    result=comm.alltoall(destinations)
    parts=[b for source in result for b in source]
    a,b=starts[comm.rank:comm.rank+2]
    if not parts:
        return sp.csr_matrix((b-a,starts[-1]))
    i,j,v=(np.concatenate(x) for x in zip(*parts))
    return sp.coo_matrix((v,(i-a,j)),shape=(b-a,starts[-1])).tocsr()


def coo(block,i,j):
    x=sp.coo_matrix(block)
    return i[x.row],j[x.col],x.data


def compact(E):
    indexes=np.unique(E.indices)
    return indexes,E[:,indexes].toarray()


def build(base,comm):
    cells=amr(base)
    C,maps,_=restrictions(cells,2)
    Cp,pmaps,_=restrictions(cells,1)
    nv=3*C.shape[1]+3
    nq=Cp.shape[1]
    faces=[(i,s) for i,c in enumerate(cells) for s in (0,1) if abs(c.bounds[2,s]-s)<1e-12]
    lift=sp.vstack([Cp[pmaps[i][s::2]] for i,s in faces],format="csr")
    lift.eliminate_zeros()
    lift=lift[:,np.unique(lift.indices)]
    nl=lift.shape[1]
    total=nv+nq+nl+4
    starts=np.linspace(0,total,comm.size+1,dtype=int)
    cell_starts=np.linspace(0,len(cells),comm.size+1,dtype=int)
    slots=np.arange(*cell_starts[comm.rank:comm.rank+2],dtype=int)
    boundary_ids=[j for j,(i,_) in enumerate(faces) if slots.size and slots[0]<=i<=slots[-1]]
    audit_ids(slots,len(cells),comm)
    audit_ids(boundary_ids,len(faces),comm)
    terms=[]
    loads=[]
    active={}
    gauges=np.arange(total-4,total)
    def insert(x,i,j,symmetric=False):
        r,c,v=coo(x,i,j)
        terms.append((r,c,v))
        if symmetric:
            terms.append((c,r,v))
    for i in slots:
        ids,E=compact(local_lift(C[maps[i]]))
        qids,Ep=compact(Cp[pmaps[i]])
        active[i]=(ids,E)
        a,m,b,mp,f,p,jac=local((cells[i],16,None))
        if jac<=0:
            raise ValueError("JACOBIAN")
        insert(E.T@a@E,ids,ids)
        insert(Ep.T@b@E,nv+qids,ids,True)
        insert(m[-3:]@E,gauges[:3],ids,True)
        insert((Ep.T@p)[None,:],gauges[3:],nv+qids,True)
        loads.append((ids,np.zeros_like(ids),E.T@f))
    face_data=[]
    for fid in boundary_ids:
        i,side=faces[fid]
        ids,E=active[i]
        d,ml,H,mu,wf,normal,X=local((cells[i],16,side))
        mid,L=compact(lift[4*fid:4*fid+4])
        lm=mid+nv+nq
        insert(L.T@d@E,lm,ids,True)
        face_data.append((ids,E,lm,L,d,H,mu,wf,normal,X))
    op=route(terms,starts,comm)
    rhs=np.asarray(route(loads,starts,comm)[:,0].toarray()).ravel()
    return op,rhs,starts,(nv,nq,nl),face_data,len(slots),len(boundary_ids)


def sample_remote(comm,starts,local_vector,needed):
    requests=[needed[(needed>=a)&(needed<b)] for a,b in zip(starts,starts[1:])]
    outgoing=[local_vector[x-starts[comm.rank]] for x in comm.alltoall(requests)]
    incoming=comm.alltoall(outgoing)
    return {i:value for ids,values in zip(requests,incoming,strict=True)
            for i,value in zip(ids,values,strict=True)}


def conservation(comm,owned,starts,state,fields,faces,rhs):
    nv,nq,nl=fields
    vertex=np.arange(owned.start,owned.end)
    lm=(vertex>=nv+nq)&(vertex<nv+nq+nl)
    reaction=-owned.action(np.where(lm,state,0.))
    velocity=(vertex<nv)
    needed=np.unique(np.concatenate([ids for face in faces for ids in (face[0],face[2])])) if faces else np.array([],int)
    remote=sample_remote(comm,starts,state,needed)
    test=np.sin(vertex+.234)
    nodal=velocity&(vertex<nv-3)
    rotations=velocity&~nodal
    discrete_force=np.bincount(vertex[nodal]%3,weights=reaction[nodal],minlength=3)
    body=np.bincount(vertex[nodal]%3,weights=rhs[nodal],minlength=3)
    discrete_torque=np.bincount(vertex[rotations]-(nv-3),weights=reaction[rotations],minlength=3)
    force=np.zeros(3)
    moment=np.zeros(3)
    worked=dg=0.
    for i,E,j,L,D,H,mu,w,normal,X in faces:
        u=E@np.array([remote[k] for k in i])
        lam=L@np.array([remote[k] for k in j])
        t=-(mu@lam)
        traction=t[:,None]*normal
        force+=w@traction
        moment+=w@np.cross(X,traction)
        worked+=(t*w)@(H@(E@np.sin(i+.234)))
        dg+=np.linalg.norm(D@u)**2
    reduce=lambda x:comm.allreduce(x,op=MPI.SUM)
    f,m=reduce(force),reduce(moment)
    norm=max(1.,owned.norm(reaction[velocity]))
    return dict(force=np.linalg.norm(f-reduce(discrete_force))/norm,
                moment=np.linalg.norm(m-reduce(discrete_torque))/norm,
                work=abs(reduce(worked)-owned.dot(test[velocity],reaction[velocity]))/norm,
                total_force=np.linalg.norm(f+reduce(body))/max(1.,np.linalg.norm(f)),
                DG=sqrt_safe(reduce(dg))/max(1,owned.norm(state[velocity])),
                traction_force=f.tolist(),traction_moment=m.tolist())


def sqrt_safe(value):
    return float(np.sqrt(value))


def pss():
    with open("/proc/self/smaps_rollup") as f:
        return next(int(v.split()[1]) for v in f if v.startswith("Pss:"))


def main(root,destination,base,full_solve=False):
    comm=MPI.COMM_WORLD
    logical=sorted(os.sched_getaffinity(0))
    if comm.size not in CON["S5"]["ranks"] or len(logical)<comm.size:
        raise ValueError("RANK_LIMIT")
    os.sched_setaffinity(0,{logical[comm.rank]})
    _,hard=resource.getrlimit(resource.RLIMIT_AS)
    resource.setrlimit(resource.RLIMIT_AS,(min(3*2**30,hard) if hard>0 else 3*2**30,hard))
    start=time.monotonic()
    op,rhs,starts,fields,faces,c,f=build(base,comm)
    dt=comm.allreduce(time.monotonic()-start,op=MPI.MAX)
    owned=Owned(comm,starts,op)
    a,b=owned.start,owned.end
    def reference(name):
        return np.load(root/f"{base}_{name}.npy",mmap_mode="r")[a:b].copy()
    result={}
    v=np.sin(np.arange(a,b)+.73)
    result["action_relative"]=owned.norm(owned.action(v)-reference("action"))/owned.norm(reference("action"))
    result["rhs_relative"]=owned.norm(rhs-reference("rhs"))/owned.norm(reference("rhs"))
    oracle=reference("state")
    state=oracle
    if base==2 or full_solve:
        ii=np.arange(a,b)
        diagonal=abs(np.asarray(op[np.arange(b-a),ii]).ravel())
        row=np.sqrt(np.asarray(op.power(2).sum(axis=1)).ravel())
        scale=1/np.sqrt(np.where(diagonal>1e-8,diagonal,np.maximum(row,1e-8)))
        state,n,r=solve(owned,rhs,scale)
        result.update(iterations=n,solve_relative=r)
    global_ids=np.arange(a,b)
    nv,nq,nl=fields
    gauge=np.where((global_ids>=nv)&(global_ids<nv+nq+nl),1.,0.)
    # Exclude the one constraint row intentionally fixing this null mode.
    datum_row=global_ids==(starts[-1]-1)
    result["joint_null_relative"]=owned.norm(np.where(datum_row,0.,owned.action(gauge)))/max(owned.norm(gauge),1)
    mechanics=conservation(comm,owned,starts,state,fields,faces,rhs)
    residual=owned.action(state)-rhs
    result["augmented_relative"]=owned.norm(residual)/owned.norm(rhs)
    nv,nq,nl=fields
    index=np.arange(a,b)
    no_gauge=np.where(index<nv+nq+nl,state,0.)
    result["original_relative"]=owned.norm(owned.action(no_gauge)-rhs)/owned.norm(rhs)
    ids={"u":index<nv,"p":(index>=nv)&(index<nv+nq),"reaction":(index>=nv+nq)&(index<nv+nq+nl)}
    result["fields_relative"]={k:owned.norm((state-oracle)[v])/max(owned.norm(oracle[v]),1) for k,v in ids.items()} if base==2 or full_solve else None
    ref=json.loads((root/f"{base}.json").read_text())
    result["DG_difference"]=abs(mechanics["DG"]-ref["DG_residual"])
    result.update(assembly_seconds=dt,mechanics=mechanics,ranks=comm.size,base=base,source_oracle_replayed=base==4 and not full_solve)
    result["ownership"]=comm.gather(dict(rank=comm.rank,cells=c,faces=f,rows=int(b-a),ghosts=int(owned.offsets[-1]-owned.n),
                                        PSS_KiB=pss(),peak_RSS_KiB=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),root=0)
    tolerance=CON["S5"]["parity"]
    checks=[result[k] for k in ("action_relative","rhs_relative","augmented_relative","original_relative","DG_difference","joint_null_relative")]
    checks.extend(mechanics[k] for k in ("force","moment","work","total_force"))
    if result["fields_relative"]:
        checks.extend(result["fields_relative"].values())
    result["passed"]=max(checks)<=tolerance
    if comm.rank==0:
        save(destination,result)


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]),len(sys.argv)>4)
