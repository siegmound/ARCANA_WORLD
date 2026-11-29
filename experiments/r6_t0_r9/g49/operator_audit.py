"""Analyze exact serialized matrices on a common R8 atlas."""
from pathlib import Path
import json
import re
import sys

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import splu

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parents[1]/"r6_t0_r6")]
import r6env
from amr import amr
from g48_sparse import restrictions,shapes

def petsc(path):
    with path.open("rb") as f:
        magic,n,m,nz=np.fromfile(f,">i4",4)
        if magic!=1211216 or n!=m: raise ValueError("PETSC_MATRIX_HEADER")
        counts=np.fromfile(f,">i4",n).astype(np.int64)
        cols=np.fromfile(f,">i4",nz).astype(np.int32)
        a=np.fromfile(f,">f8",nz).astype(float)
        tag,width=np.fromfile(f,">i4",2)
        rhs=np.fromfile(f,">f8",width).astype(float)
        if tag!=1211214 or width!=n or f.read(1) or counts.sum()!=nz:
            raise ValueError("PETSC_VECTOR_HEADER")
    A=csr_matrix((a,cols,np.r_[0,np.cumsum(counts)]),shape=(n,n))
    A.sort_indices()
    return A,rhs

def norm(a): return np.linalg.norm(a)
def err(a,b): return float(norm(a-b)/max(norm(b),1.))
def components(x,y,nv=12681):
    return dict(original_velocity=err(x[:nv],y[:nv]),Q2=err(x[:nv-3],y[:nv-3]),
                rotation=err(x[nv-3:nv],y[nv-3:nv]),
                absolute_rotation=float(norm(x[nv-3:nv]-y[nv-3:nv])),
                pressure_reaction_gauge=err(x[nv:],y[nv:]))

def physical(deltas,reference):
    cells=amr(4)
    C,maps,_=restrictions(cells,2)
    z,w,N,_,_=shapes(12)
    n=C.shape[1]
    nv=n*3+3
    fields=np.column_stack([reference,*deltas])
    nodes=fields[:3*n].reshape(n,3,-1)
    rot=fields[3*n:nv]
    Xaxes=np.eye(3)
    mass=None
    rhs=np.zeros((n,9))
    integrals=np.zeros(fields.shape[1])
    gram=np.zeros((3,3))
    cache=[]
    for i,cell in enumerate(cells):
        X,J=cell.map(z)
        weight=w*np.linalg.det(J)
        E=C[maps[i]]
        G=np.moveaxis(np.cross(Xaxes[:,None,:],X),0,-1)
        u=np.einsum("qj,jad->qad",N,(E@nodes.reshape(n,-1)).reshape(27,3,-1))+G@rot
        integrals+=np.einsum("qad,qad,q->d",u,u,weight)
        local=E.T@csr_matrix(N.T@(N*weight[:,None]))@E
        mass=local if mass is None else mass+local
        rhs+=E.T@(N.T@(G.reshape(len(X),9)*weight[:,None]))
        gram+=np.einsum("qai,qaj,q->ij",G,G,weight)
        cache.append((E,X,weight))
    projection=splu(mass.tocsc()).solve(rhs).reshape(n,3,3)
    residual=np.zeros((3,3),dtype=np.longdouble)
    for E,X,weight in cache:
        G=np.moveaxis(np.cross(Xaxes[:,None,:],X),0,-1)
        p=(N@(E@projection.reshape(n,9))).reshape(len(X),3,3)
        delta=(G-p).astype(np.longdouble)
        residual+=np.einsum("qai,qaj,q->ij",delta,delta,weight.astype(np.longdouble))
    ratio=np.sqrt(np.linalg.eigvalsh(np.asarray(residual,float))/np.linalg.eigvalsh(gram))
    modes=np.vstack((-projection.reshape(3*n,3),np.eye(3),
                     np.zeros((reference.size-nv,3))))
    return np.sqrt(integrals[1:]/integrals[0]).tolist(),ratio.tolist(),modes

def precise(A,b,x):
    residue=A@x-b
    idx=np.argsort(abs(residue))[-16:]
    result=[]
    for i in idx:
        a,z=A.indptr[i:i+2]
        refined=np.sum(A.data[a:z].astype(np.longdouble)*x[A.indices[a:z]].astype(np.longdouble))-np.longdouble(b[i])
        result.append((abs(float(refined)),abs(float(refined-residue[i]))))
    return dict(rows=len(idx),max_residual=max(v[0] for v in result),
                max_rounding_of_dot=max(v[1] for v in result),mantissa_bits=np.finfo(np.longdouble).nmant)

def isolate(A,b,answers,states,near):
    """Invert the first-order response with one common reference LU."""
    from scipy.linalg import eigh,svd
    U=states[0]
    lu=splu(A.tocsc())
    parts=[]
    for rank,(P,q),x in zip((2,4,8),answers[1:],states[1:],strict=True):
        delta=(P-A).astype(np.longdouble)
        forcing_a=-np.asarray(delta@x.astype(np.longdouble),float)
        forcing_b=q-b
        da,db=lu.solve(np.column_stack((forcing_a,forcing_b))).T
        parts.append(dict(rank=rank,operator_velocity_norm=components(U+da,U)["original_velocity"],
                          rhs_velocity_norm=components(U+db,U)["original_velocity"],
                          combined_response=components(U+da+db,U)["original_velocity"],
                          observed_response=components(x,U)["original_velocity"]))
    nv=12681
    rng=np.random.default_rng(192)
    V=np.linalg.qr(np.column_stack((near[:nv],rng.normal(size=(nv,3)))))[0]
    H=V.T@(A[:nv,:nv]@V)
    H=(H+H.T)*.5
    B=A[nv:,:nv]@V
    Q,singular,_=svd(B,full_matrices=False)
    C=Q[:,:4].T@B
    W=H+np.eye(6)*max(np.linalg.norm(H)*1e-9,1e-15)
    S=C@np.linalg.solve(W,C.T)
    S=(S+S.T)*.5
    zero=np.zeros((6,4))
    P=np.block([[W,zero],[zero.T,S]])
    Op=np.block([[H,C.T],[C,np.zeros((4,4))]])
    np.linalg.cholesky(P)
    spectrum=eigh(Op,P,eigvals_only=True)
    return dict(first_order=parts,reduced_preconditioner=dict(
        dimension=10,SPD_cholesky=True, min_velocity_block_eigen=float(np.linalg.eigvalsh(W)[0]),
        min_schur_eigen=float(np.linalg.eigvalsh(S)[0]),coupling_singular_values=singular.tolist(),
        spectrum=spectrum.tolist(),full_MPI_qualified=False))

def run(data,source,out):
    ref=np.load(source/"4_state.npy")
    A,b=petsc(data/"rank_1.txt.petsc")
    same=np.loadtxt(data/"rank_1.txt.common")
    states=[]
    answers=[]
    rows=[]
    for rank in (1,2,4,8):
        P,q=petsc(data/f"rank_{rank}.txt.petsc")
        ans=np.loadtxt(data/f"rank_{rank}.txt")[:,2]
        states.append(ans)
        answers.append((P,q))
        M=P-A
        r=dict(ranks=rank,operator_frobenius=float(norm(M.data)/norm(A.data)),
               max_abs_entry_difference=float(max(abs(M.data),default=0.)),rhs=err(q,b),
               own_residual=float(norm(P@ans-q)/norm(q)),on_serial_operator=float(norm(A@ans-b)/norm(b)),
               coefficients=components(ans,ref),selected_rows_longdouble=precise(P,q,ans))
        logs=(data/f"rank_{rank}.log").read_text()
        pss=re.search(r"aggregate_PSS_KiB ([\d.e+]+)",logs)
        r["aggregate_PSS_KiB"]=float(pss[1]) if pss else None
        if rank!=1:
            log=(data/f"rank_{rank}.txt.mpi").read_text()
            r["PETSc_mpi_event_totals"]=[x.strip() for x in log.splitlines()
                  if any(k in x for k in ("MPI Messages","MPI Message Length","MPI Reductions"))]
        rows.append(r)
    errors,angles,near=physical([x-ref for x in states]+[same[:,1]-same[:,0]],ref)
    for row,e in zip(rows,errors[:4],strict=True): row["physical_velocity_L2_relative"]=e
    common=dict(coefficients=components(same[:,1],same[:,0]),physical_velocity_L2_relative=errors[-1],
                respective_residual=[float(norm(A@v-b)/norm(b)) for v in same.T])
    result=dict(rows=rows,same_matrix_RHS_UMFPACK_MUMPS=common,
                rotation_Q2_relative_unrepresentable_norm=angles,
                rotation_quasi_mode_relative_operator_norm=[float(norm(v)/norm(m)/norm(A.data))
                                                            for v,m in zip((A@near).T,near.T,strict=True)],
                perturbation=isolate(A,b,answers,states,near),
                historical_threshold=1e-10,all_rank_original_pass=all(x["coefficients"]["original_velocity"]<=1e-10 for x in rows))
    with out.open("x") as f: json.dump(result,f,indent=2,allow_nan=False); f.write("\n")
if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
