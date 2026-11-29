"""Independent large-system SPD blocks with conserved true-residual checks."""
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy import sparse as sp
from scipy.linalg import cho_factor,cho_solve
from scipy.sparse.csgraph import reverse_cuthill_mckee
from scipy.sparse.linalg import LinearOperator,minres,spilu,splu,spsolve_triangular

from accuracy import components

HERE=Path(__file__).resolve().parent
PIN=json.loads((HERE/"preconditioner_pin.json").read_text())


def run(out,source,ref,natural=False):
    start=time.monotonic()
    A=sp.load_npz(source/"operator.npz").tocsr()
    b=np.load(source/"rhs.npy")
    xref=np.load(ref)
    l=json.loads((source/"layout.json").read_text())
    nv,nq=l["nv"],l["npres"]
    W=A[:nv,:nv]+sp.load_npz(source/"velocity_mass.npz")
    W=(W+W.T)*.5
    mass_p=splu(sp.load_npz(source/"pressure_mass.npz").tocsc())
    mass_l=splu(sp.load_npz(source/"trace_L2_mass.npz").tocsc())
    scale=np.asarray(A[-4:,:-4].power(2).sum(axis=1)).ravel()
    if np.any(scale<=0):
        raise ValueError("GAUGE_SCALE")
    direct=splu(W.tocsc())
    n=nv-3
    V=W[:n,:n].tocsr()
    order=reverse_cuthill_mckee(V,symmetric_mode=True)
    ilu=spilu(V[order][:,order].tocsc(),permc_spec="NATURAL",diag_pivot_thresh=0,
        drop_tol=PIN["ILU"]["drop"],fill_factor=PIN["ILU"]["fill_factor"],options={"SymmetricMode":True,"Equil":False})
    if not all(np.array_equal(p,np.arange(n)) for p in (ilu.perm_r,ilu.perm_c)) or np.min(ilu.U.diagonal())<=0:
        raise ValueError("ILU_SPD_PIVOTS_OR_PERMUTATION")
    L=ilu.L.tocsr()
    LT=L.T.tocsc()
    di=ilu.U.diagonal()
    E=np.zeros((nv,6))
    for i in range(3):
        E[i:n:3,i]=1.
        E[n+i,3+i]=1.
    block=cho_factor(E.T@(W@E))
    rotation=cho_factor(W[n:,n:].toarray())
    def sparse_coarse(v):
        x=spsolve_triangular(L,v[:n][order],lower=True,unit_diagonal=True)/di
        x=spsolve_triangular(LT,x,lower=False,unit_diagonal=True)
        result=np.empty(nv)
        result[order]=x
        result[n:]=cho_solve(rotation,v[n:])
        return result+E@cho_solve(block,E.T@v)

    rows={}
    trace_record=None
    if natural:
        from trace_norm import make_trace
        exact,rational,_,trace_record=make_trace(source)
        variants=(("factored_exact_trace",direct.solve,exact),("incomplete_coarse_rational_trace",sparse_coarse,rational))
    else:
        variants=(("factored",direct.solve,mass_l.solve),("incomplete_with_coarse",sparse_coarse,mass_l.solve))
    for key,vel,trace in variants:
        tic=time.monotonic()
        def apply(v):
            return np.r_[vel(v[:nv]),mass_p.solve(v[nv:nv+nq]),
                         trace(v[nv+nq:-4]),v[-4:]/scale]
        M=LinearOperator(A.shape,matvec=apply,dtype=float)
        rng=np.random.default_rng(379)
        a,c=rng.normal(size=(2,len(b)))
        aa,cc=apply(a),apply(c)
        symmetry=abs(a@cc-c@aa)/max(np.linalg.norm(a)*np.linalg.norm(cc),1.)
        if min(a@aa,c@cc)<=0 or symmetry>1e-11:
            raise ValueError("SPD_PROBE")
        count=[]
        coef=np.zeros(len(b))
        best=float("inf")
        iterations=[]
        for _ in range(PIN["refinement_rounds"]):
            remain=PIN["steps"]-len(count)
            if remain<=0: break
            z,info=minres(A,b-A@coef,M=M,maxiter=remain,rtol=1e-14,
                 callback=lambda x:count.append(1),check=True)
            coef+=z
            best=float(np.linalg.norm(A@coef-b)/np.linalg.norm(b))
            iterations.append(dict(cumulative_iterations=len(count),residual=best,info=int(info)))
            if best<=PIN["tolerance"]: break
        rows[key]=dict(minres_seconds=time.monotonic()-tic,symmetry_probe=float(symmetry),rounds=iterations,
                residual_pass=best<=PIN["tolerance"],reference_coefficients=components(coef,xref),
                natural_trace_offline_control=natural,scalable_MPI=False)
    out.write_text(json.dumps(dict(seconds=time.monotonic()-start,rows=rows,trace=trace_record),indent=2,allow_nan=False)+"\n")

if __name__=="__main__":
    run(*(Path(v) for v in sys.argv[1:4]),natural=sys.argv[4:]==['natural'])
