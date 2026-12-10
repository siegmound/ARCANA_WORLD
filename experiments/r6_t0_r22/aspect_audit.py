"""Compare untouched native assembly to the independent G46 FE reconstruction."""
from collections import Counter
import json
from pathlib import Path
import re
import sys
import numpy as np
from scipy import sparse
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_thermo_provider_pilot_v1/g46_constrained_gauge_v1"))
from oracle import constraint

def main(case,target):
    cfg=json.loads((HERE/"aspect_contract.json").read_text())["gates"]
    out=case/"output"
    marker=(out/"r22_0_registration.dat").read_text().split()
    if marker!=["1","0"]:
        raise ValueError(f"Uncontrolled native assembler count: {marker}")
    def load(s):return np.loadtxt(out/f"G46_s0_r0_{s}.dat",ndmin=2)
    raw=load("STATE")
    kdim=int(raw[:,0].max())+1
    cells={line.split()[0] for line in (out/"G45_s0_r0_CELLS.dat").read_text().splitlines()}
    count=Counter()
    lhs_rows=[];lhs_cols=[];values=[]
    rhs=np.zeros(kdim)
    for line in (out/"r22_0_cells.dat").open():
        kind,c,n,payload=line.split(maxsplit=3)
        n=int(n)
        if kind!="cell" or c not in cells or n!=89:
            raise ValueError("Wrong native Stokes cell or finite element")
        count[c]+=1
        x=np.fromstring(payload,sep=" ")
        if x.size!=n*n+2*n or not np.isfinite(x).all():
            raise ValueError("Native local matrix/RHS structure")
        if count[c]==1:
            ids=x[:n].astype(int)
            lhs_rows.extend(np.repeat(ids,n));lhs_cols.extend(np.tile(ids,n));values.extend(x[2*n:])
            np.add.at(rhs,ids,x[n:2*n])
    if set(cells)!=set(count) or len(set(count.values()))!=1:
        raise ValueError("Inconsistent owned-cell coverage")
    native=sparse.coo_matrix((values,(lhs_rows,lhs_cols)),shape=(kdim,kdim)).tocsr()
    km=load("KM");b=load("B")
    scales=load("SUMMARY")[0]
    pscale=scales[4]
    rr=np.r_[km[:,0],b[:,0],b[:,1]].astype(int)
    cc=np.r_[km[:,1],b[:,1],b[:,0]].astype(int)
    vv=np.r_[km[:,2],pscale*b[:,2],pscale*b[:,2]]
    oracle=sparse.coo_matrix((vv,(rr,cc)),shape=native.shape).tocsr()
    matrix_error=float(sparse.linalg.norm(native-oracle)/sparse.linalg.norm(oracle))
    action=load("ACTION")
    rhs_ref=np.zeros(kdim);rhs_ref[action[:,0].astype(int)]=action[:,1]
    rhs_error=float(np.linalg.norm(rhs-rhs_ref)/np.linalg.norm(rhs_ref))
    stokes=raw[raw[:,1]<4]; ids=stokes[:,0].astype(int)
    rows=load("C")
    transform,free,lift=constraint(rows,ids)
    u=stokes[:,5].copy()
    u[stokes[:,1]==3]/=pscale
    original=native[ids][:,ids]
    residual=float(np.linalg.norm(transform.T@(original@u-rhs[ids]))/max(np.linalg.norm(rhs),1e-30))
    c_error=float(np.linalg.norm(u-transform@u[free]-lift)/max(np.linalg.norm(u),1.))
    text=(case/"STDOUT.txt").read_text()
    nonlin=float(re.findall(r"Relative nonlinear residual .*?: ([0-9.e+-]+)",text)[-1])
    analytic=[float(v) for v in re.findall(r"Errors u_L1, p_L1, u_L2, p_L2 topo_L2: ([^\n]+)",text)[-1].split(",")]
    interior=load("PSINT7")
    # Same condensed H partition and Gauss7 signed-flux cross-check as G46.
    interior_norm=float(np.linalg.norm(interior[:,1]))
    report={"native_assembler_registration":True,"single_owner_cells":len(cells),"assembly_passes":min(count.values()),
            "Q2_Q1_local_dofs":89,"pressure_scaling":float(pscale),"native_backend":"Trilinos block AMG",
            "operator_relative":matrix_error,"body_RHS_relative":rhs_error,"live_solution_C_defect":c_error,
            "original_condensed_relative_residual":residual,"native_nonlinear":nonlin,"analytic_uL1_pL1_uL2_pL2_topoL2":analytic,
            "uniform_internal_face_raw_Gauss7_norm":interior_norm,"frame":"analytic prescribed velocity; rigid rotations do not satisfy homogeneous boundary conditions",
            "uniform_PASS":matrix_error<=cfg["operator"] and rhs_error<=cfg["operator"] and c_error<=cfg["operator"] and
                nonlin<=cfg["native_nonlinear"] and residual<=cfg["native_nonlinear"],
            "AMR_MPI_promotion":False}
    with target.open("x") as stream:json.dump(report,stream,indent=2,allow_nan=False)

if __name__=="__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
