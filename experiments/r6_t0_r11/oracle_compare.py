"""Independent frozen S5/G49 comparison in canonical coefficient order."""
from decimal import Decimal, localcontext
import json
from pathlib import Path
import sys

import numpy as np
from scipy import sparse as sp
from scipy.linalg import block_diag, cho_factor, cho_solve, eigh
from scipy.sparse.linalg import LinearOperator, minres, splu

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r9/g49"))
from operator_audit import components, petsc, physical


def backward(A,x,b):
    y=A@x-b
    norm=lambda v: float(np.linalg.norm(v,np.inf))
    bound=float(np.asarray(abs(A).sum(axis=1)).max())*norm(x)+norm(b)
    component=abs(A)@abs(x)+abs(b)
    return {"residual_relative_2":float(np.linalg.norm(y)/np.linalg.norm(b)),
            "backward_relative_inf":norm(y)/bound,
            "backward_componentwise":norm(y/np.maximum(component,np.finfo(float).tiny))}


def higher_precision(A,b,x,modes):
    A=A.tocsr()
    selected=[]
    for mode in modes.T:
        # Six largest coordinates from the nearly cancelling rows by product scale.
        near=abs(A)@abs(mode)
        selected.extend(np.argsort(near)[-6:].tolist())
    selected=sorted(set(selected))
    with localcontext() as ctx:
        ctx.prec=65
        convert=lambda v:Decimal.from_float(float(v))
        deltas=[]
        original=[]
        for row in selected:
            i,j=A.indptr[row:row+2]
            coefficients=A.data[i:j]
            columns=A.indices[i:j]
            for mode in modes.T:
                exact=sum((convert(a)*convert(mode[k]) for a,k in zip(coefficients,columns,strict=True)),Decimal())
                deltas.append(abs(float(exact)-(coefficients@mode[columns])))
            rr=sum((convert(a)*convert(x[k]) for a,k in zip(coefficients,columns,strict=True)),Decimal())-convert(b[row])
            original.append(abs(float(rr)))
    wide=A.astype(np.longdouble)
    X=modes.astype(np.longdouble)
    K=X.T@(wide@X)
    S=modes.T@(A@modes)
    return dict(decimal_digits=65,rows=selected,mode_row_rounding_max=max(deltas),
                max_decimal_solution_residual=max(original),
                projected_matrix_baseline=S.tolist(),projected_matrix_longdouble=np.asarray(K,float).tolist(),
                projected_matrix_rounding_norm=float(np.linalg.norm(K-S)),
                frozen_operator_only=True)


def saddle_blocks(small):
    A=sp.load_npz(small/"operator.npz").toarray()
    b=np.load(small/"rhs.npy")
    l=json.loads((small/"layout.json").read_text())
    nv=l["nv"]
    W=A[:nv,:nv]+sp.load_npz(small/"velocity_mass.npz").toarray()
    J=A[nv:-4,:nv]
    AW=cho_factor((W+W.T)*.5)
    S=J@cho_solve(AW,J.T)
    e=np.ones(len(J))/np.sqrt(len(J))
    G=A[-4:,:-4]
    G2=np.sum(G*G,axis=1)
    S=(S+S.T)*.5+(e[:,None]@e[None,:])*np.max(np.diag(S))
    P_exact=block_diag(W,S,np.diag(G2))
    Mp=sp.load_npz(small/"pressure_mass.npz").toarray()
    Mt=sp.load_npz(small/"trace_L2_mass.npz").toarray()
    P_mass=block_diag(W,Mp,Mt,np.diag(G2))
    P_diag=block_diag(np.diag(W.diagonal()),Mp,Mt,np.diag(G2))
    results={}
    for name,P in (("exact_augmented_strain_and_schur",P_exact),("pressure_and_trace_mass",P_mass),
                   ("diagonal_primal_pressure_and_trace_mass",P_diag)):
        C=cho_factor((P+P.T)*.5)
        eig=eigh((A+A.T)*.5,(P+P.T)*.5,eigvals_only=True)
        M=LinearOperator(A.shape,matvec=lambda x:cho_solve(C,x))
        count=[]
        x,info=minres(A,b,M=M,maxiter=1600,rtol=1e-14,
                      callback=lambda _:count.append(1),check=True)
        residual=float(np.linalg.norm(A@x-b)/np.linalg.norm(b))
        results[name]=dict(SPD=True,absolute_spectrum_minmax=[float(abs(eig).min()),float(abs(eig).max())],
                           iterations=len(count),info=int(info),true_relative_residual=residual,
                           solved_to_frozen_tolerance=residual<=1e-10)
    return dict(dimension=A.shape[0],gauge_count=4,pressure_null_completion=True,
                pressure_trace_joint_null_residual=float(np.linalg.norm(J.T@e)),
                trace_metric="L2 mass control; no full-domain natural norm qualification",variants=results)


def main(out,s5,small,historical,g49):
    S=sp.load_npz(s5/"operator.npz").tocsr()
    f=np.load(s5/"rhs.npy")
    A,b=petsc(g49/"rank_1.txt.petsc")
    xold=np.load(historical/"4_state.npy")
    action=np.load(historical/"4_action.npy")
    archived_rhs=np.load(historical/"4_rhs.npy")
    xnative=np.loadtxt(g49/"rank_1.txt")[:,2]
    rel=lambda d,x:float(np.linalg.norm(d)/max(1.,np.linalg.norm(x)))
    action_replay=rel(S@np.sin(np.arange(S.shape[0])+.73)-action,action)
    replay=rel(f-archived_rhs,archived_rhs)
    if max(action_replay,replay)>1e-10:
        raise ValueError("S5_ORACLE_REPLAY")
    parts=(("velocity",0,12681),("pressure",12681,13247),
           ("trace",13247,A.shape[0]-4),("gauge",A.shape[0]-4,A.shape[0]))
    blocks={}
    for i,l,r in parts:
        for j,a,z in parts:
            D=S[l:r,a:z]
            M=A[l:r,a:z]
            blocks[i+"_"+j]={"relative":rel((M-D).data,D.data),"max_abs":float(max(abs((M-D).data),default=0.))}
    errors,angles,modes=physical([xnative-xold],xold)
    n=12678
    R=sp.csr_matrix(modes[:n])
    k=A.shape[0]-n-3
    T=sp.bmat([[sp.eye(n),R,None],[None,sp.eye(3),None],[None,None,sp.eye(k)]],format="csr")
    H=T.T@A@T
    lt=splu(H.tocsc())
    transformed=T@lt.solve(T.T@b)
    lu=splu(A.tocsc())
    plain=lu.solve(b)
    diagnostics={key:{"on_G49":backward(A,x,b),"on_S5":backward(S,x,f),
                      "relative_to_S5_coefficients":components(x,xold)}
                 for key,x in (("S5_frozen",xold),("G49_R10_MUMPS",xnative),
                               ("G49_R11_plain_SuperLU",plain),("G49_R11_congruent_SuperLU",transformed))}
    # Known difference in operators on the same archived state isolates the
    # formulation/assembly perturbation without refactoring historical S5.
    asym=rel((A-A.T).data,A.data)
    data=dict(canonical_dimension=A.shape[0],S5_action_replay=action_replay,S5_rhs_replay=replay,
              matrix_delta_frobenius=rel((A-S).data,S.data),rhs_delta=rel(b-f,f),block_deltas=blocks,
              cross_operator_effect_on_S5_vector=rel((A-S)@xold-(b-f),f),G49_symmetry=asym,
              cross_solve_diagnostics=diagnostics,basis_reconstructed_forward_difference=components(transformed,plain),
              historical_gate=1e-10,historical_G49_physical_L2=errors[0],rotation_distance=angles,
              precision=higher_precision(A,b,transformed,modes),small_preconditioners=saddle_blocks(small),
              native_and_restart_cases=0)
    out.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    np.save(out.with_name("G49_transformed_state.npy"),transformed)


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
