"""Refine four same-matrix/cross-load solutions of the frozen assembled operators."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy import sparse as sp
from scipy.sparse.linalg import LinearOperator, onenormest, splu

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r9/g49"))
from operator_audit import components,petsc,physical
from decimal import Decimal, localcontext
PIN=json.loads((HERE/"contract.json").read_text())


def refine(Awide, rhs, factor):
    b=rhs.astype(np.longdouble)
    x=factor.solve(rhs).astype(np.longdouble)
    residual=[]
    best=x.copy()
    for i in range(PIN["G49"]["refinement_steps"]+1):
        r=b-Awide@x
        value=float(np.linalg.norm(r)/np.linalg.norm(b))
        residual.append(value)
        if value<=min(residual):
            best=x.copy()
        if i<PIN["G49"]["refinement_steps"]:
            x+=factor.solve(np.asarray(r,float)).astype(np.longdouble)
    return best,residual


def run(output,r11,r10,s5):
    if digest(r11/"MANIFEST.json")!=PIN["R11_manifest"]:
        raise ValueError("R11_MANIFEST")
    Q=sp.load_npz(r11/"s5_496/operator.npz").tocsr()
    f=np.load(r11/"s5_496/rhs.npy")
    A,b=petsc(r10/"g49/rank_1.txt.petsc")
    old=np.load(s5/"4_state.npy")
    states={}
    convergence={}
    matrices={}
    conditions={}
    for name,M in (("S5",Q),("G49",A)):
        H=M.astype(np.longdouble)
        matrices[name]=H
        factor=splu(M.tocsc(),permc_spec="COLAMD")
        Inv=LinearOperator(M.shape,matvec=factor.solve,rmatvec=lambda v:factor.solve(v,trans="T"),dtype=float)
        conditions[name]=float(abs(M).sum(axis=0).max()*onenormest(Inv))
        for k,rhs in (("S5",f),("G49",b)):
            key=name+"_"+k
            states[key],convergence[key]=refine(H,rhs,factor)
    alternative,second=refine(matrices["S5"],f,splu(Q.tocsc(),permc_spec="MMD_AT_PLUS_A"))
    p,q=states["S5_S5"],states["G49_G49"]
    rel=lambda x,y:components(x,y)["original_velocity"]
    fields,_,_=physical([np.asarray(v-p,float) for v in (q,alternative,old)],np.asarray(p,float))
    Cwide=(A-Q).astype(np.longdouble)
    impulse_rhs=(b-f).astype(np.longdouble)
    impulse_all=impulse_rhs-Cwide@p
    # Decimal checks on the refined reference residual independent of CSR dot accumulation.
    with localcontext() as ctx:
        ctx.prec=60
        r=(f.astype(np.longdouble)-matrices["S5"]@p)
        selected=np.argsort(abs(r))[-12:]
        wide=[]
        for i in selected:
            i0,i1=Q.indptr[i:i+2]
            v=sum((Decimal.from_float(float(a))*Decimal(str(p[j])) for a,j in zip(Q.data[i0:i1],Q.indices[i0:i1],strict=True)),Decimal())
            wide.append(abs(float(Decimal.from_float(float(f[i]))-v)))
    stats=dict(onorm_condition_estimates_lower_bounds=conditions,residual_relative_2_wide=convergence,
         alternate_order_S5_refinement=second,alternate_order_S5_coefficients=rel(alternative,p),
         approximate_historical_oracle_forward_error=rel(old,p),historical_R11_immutable=True,
         refined_operator_difference=rel(q,p),coefficient_difference_pass=rel(q,p)<=1e-10,
         crossover=dict(rhs_only=rel(states["G49_G49"],states["G49_S5"]),
                        matrix_only=rel(states["G49_S5"],p),other_rhs_path=rel(states["S5_G49"],p)),
         assembly_perturbation_on_S5=float(np.linalg.norm(impulse_all)/np.linalg.norm(f)),
         refined_physical_velocity_L2=fields[0],alternate_physical_L2=fields[1],historical_S5_physical_error=fields[2],
         sampled_decimal_residual=dict(digits=60,rows=selected.tolist(),max_abs=max(wide)),
         extended_mantissa_bits=int(np.finfo(np.longdouble).nmant)+1,
         tolerance=1e-10,oracle_replaced=False)
    output.write_text(json.dumps(stats,indent=2,allow_nan=False)+"\n")
    for name,x in states.items():
        np.save(output.with_name(name+"_refined.npy"),x)


def digest(path):
    import hashlib
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


if __name__=="__main__":
    run(*(Path(v) for v in sys.argv[1:]))
