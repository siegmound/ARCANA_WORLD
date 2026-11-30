"""Independent tensor quadrature and block contractions on the frozen S5 atlas."""
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy import sparse
from scipy.special import roots_legendre

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/"r6_t0_r14"),str(HERE.parent/"r6_t0_r12")]
from g49_audit import block_errors, inputs
from r6env import Executor
from amr import amr
from g48_sparse import reduced, basis

PIN=json.loads((HERE/"contract.json").read_text())


@lru_cache(maxsize=6)
def rule(order, dim):
    v,w=roots_legendre(order)
    return np.array(list(product(v,repeat=dim))),np.prod(np.array(list(product(w,repeat=dim))),axis=1)


def geometry(cell,z):
    """Analytic normalized radial map, independent of Cell.map's Jacobian."""
    a=np.eye(3)[(cell.patch//2+1)%3]
    n=(-1)**(cell.patch%2)*np.eye(3)[cell.patch//2]
    b=np.cross(n,a)
    width=np.diff(cell.bounds,axis=1)[:,0]*.5
    x,y,r=(cell.bounds.mean(axis=1)+z*width).T
    r=r+1.
    scale=np.sqrt(1.+x*x+y*y)
    e=(n+x[:,None]*a+y[:,None]*b)/scale[:,None]
    dx=(a-(e@a)[:,None]*e)*(r*width[0]/scale)[:,None]
    dy=(b-(e@b)[:,None]*e)*(r*width[1]/scale)[:,None]
    dr=e*width[2]
    return r[:,None]*e,np.stack((dx,dy,dr),axis=2)


@lru_cache(maxsize=6)
def tabulate(order, side):
    if side is None:
        z,w=rule(order,3)
    else:
        xy,w=rule(order,2)
        z=np.c_[xy,np.full(len(xy),2*side-1)]
    N,D=basis(z,2)
    Q=basis(z,1)[0]
    return z,w,N,D,Q


def integrate(job):
    c,q,side=job
    z,w,N,D,Q=tabulate(q,side)
    X,J=geometry(c,z)
    R=np.cross(np.eye(3)[:,None,:],X).transpose((1,0,2))
    if side is not None:
        area=np.cross(J[:,:,0],J[:,:,1])
        norm=np.linalg.norm(area,axis=1)
        normal=area/norm[:,None]*(2*side-1)
        weights=w*norm
        h=(N[:,:,None]*normal[:,None,:]).reshape(len(z),81)
        H=np.column_stack((h,np.einsum("qia,qa->qi",R,normal)))
        mu=Q[:,side::2]
        return (mu.T*weights)@H,(mu.T*weights)@mu,H,mu,weights,normal,X
    det=np.linalg.det(J)
    weights=w*det
    grad=np.einsum("qij,qjk->qik",D,np.linalg.inv(J))
    A=np.zeros((84,84))
    G=grad.reshape(len(z),81)
    dot=sum((grad[:,:,a].T*weights)@grad[:,:,a] for a in range(3))
    for a in range(3):
        for b in range(3):
            A[a:81:3,b:81:3]=(grad[:,:,b].T*weights)@grad[:,:,a]+(dot if a==b else 0)
    M=np.zeros_like(A)
    nodal=(N.T*weights)@N
    for a in range(3):
        M[a:81:3,a:81:3]=nodal
        M[a:81:3,81:]=(N.T*weights)@R[:,:,a]
    M[81:,:81]=M[:81,81:].T
    M[81:,81:]=sum((R[:,:,a].T*weights)@R[:,:,a] for a in range(3))
    B=np.column_stack((-(Q.T*weights)@G,np.zeros((8,3))))
    radius=np.linalg.norm(X,axis=1)
    force=((np.pi**2*np.cos(np.pi*(radius-1))+4*np.pi*np.sin(np.pi*(radius-1))/radius)[:,None]*R[:,2]
           +np.array([0.,0.,1.])+.4*X)
    load=np.r_[((N.T*weights)@force).ravel(),np.einsum("qia,qa,q->i",R,force,weights)]
    return A,M,B,(Q.T*weights)@Q,load,Q.T@weights,float(det.min())


def assemble(base,order,workers):
    cells=amr(base)
    with Executor(integrate,workers,3*len(cells),seconds=PIN["limits"]["seconds_per_mesh_order"]) as pool:
        d=reduced(cells,order,pool)
    J=sparse.vstack((d["B"],d["Dc"]),format="csr")
    G=sparse.block_diag((d["M"][-3:],sparse.csr_matrix(d["pint"][None,:]),
                         sparse.csr_matrix((0,d["nl"]))),format="csr")
    K=sparse.bmat([[d["A"],J.T],[J,None]],format="csr")
    A=sparse.bmat([[K,G.T],[G,None]],format="csr")
    b=np.r_[d["F"],np.zeros(J.shape[0]+4)]
    return A,b,dict(cells=len(cells),faces=len(d["faces"]),min_det=d["min_det"])


def run(out,r11,r12):
    out.mkdir()
    prior=inputs(r11,r12)
    for base in PIN["G49_E"]["mesh_bases"]:
        n=len(amr(base))
        layout,Q,f,native,rhs,hashes=prior[n]
        candidates={}
        cases=[]
        for q in PIN["G49_E"]["orders"]:
            start=time.monotonic()
            A,b,info=assemble(base,q,PIN["limits"]["quadrature_workers"])
            info.update(order=q,elapsed_s=time.monotonic()-start)
            diffs,zeros=block_errors(layout,native,rhs,A,b)
            info.update(vs_frozen_G49=diffs,off_block_delta= zeros)
            s5_delta,s5_zeros=block_errors(layout,Q,f,A,b)
            info.update(vs_frozen_S5=s5_delta,vs_S5_off_block_delta=s5_zeros)
            sparse.save_npz(out/f"A{n}_q{q}.npz",A)
            np.save(out/f"b{n}_q{q}.npy",b)
            candidates[q]=(A,b)
            cases.append(info)
            print(n,q,info["faces"],info["elapsed_s"],flush=True)
        compares={}
        for a,b in ((16,20),(20,24)):
            Q,f=candidates[b]
            A,rhs=candidates[a]
            errors,off=block_errors(layout,Q,f,A,rhs)
            compares[f"{a}_{b}"]=dict(blocks=errors,off_block_delta=off,max_normalized=max(v["normalized"] for v in errors.values()))
        result=dict(cases=cases,convergence=compares,rank_hashes=dict(zip(PIN["G49_E"]["ranks"],hashes,strict=True)),
                    identical_g49_ranks=len(set(hashes))==1,proposal_active=False)
        (out/f"mesh{n}.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
