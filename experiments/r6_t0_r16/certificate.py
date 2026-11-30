"""Apply the frozen R14 proposal to sealed R15 quadrature and preserved MPI states."""
from pathlib import Path
import json
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r15"))
from rank_postflight import R12, S5, refine, inputs, sealed
from g49_audit import block_errors
from gravity import digest, load

PROPOSAL=HERE.parent/"r6_t0_r14/g49_equivalence_proposed.json"
LIMITS=load(PROPOSAL)
R15=load(HERE/"contract.json")["R15_manifest"]
R11="58b3ad08d1e741b84fbfedd6943f4849862cc8d2d9fec064baf7509e784dcd82"


def clause(value, limit):
    value=float(value)
    if not np.isfinite(value) or value<0:
        raise ValueError("INVALID_CLAUSE_METRIC")
    return dict(value=value,limit=limit,verdict="PASS" if value<=limit else "FAIL")


def structural_max(D,nv,p,t):
    coo=D.tocoo()
    rg=np.searchsorted([nv,p,t,t+3],coo.row,side="right")
    cg=np.searchsorted([nv,p,t,t+3],coo.col,side="right")
    seen=(rg==0)&(cg==0)
    for a,b in ((0,1),(0,2),(0,3),(1,4)):
        seen |= ((rg==a)&(cg==b))|((rg==b)&(cg==a))
    return float(np.max(abs(coo.data[~seen]),initial=0.))


def unchecked_energy(K,x):
    y=x.astype(np.longdouble)
    A=K.astype(np.longdouble)
    energy=float(y@(A@y))
    operations=int(np.max(np.diff(A.indptr),initial=0))+len(y)
    bound=float(4*operations*np.finfo(np.longdouble).eps*(abs(y)@(abs(A)@abs(y))))
    if energy<0:
        disposition="ROUNDING_NEAR_ZERO" if energy>=-bound else "NEGATIVE_BEYOND_ROUNDING"
    else:
        disposition="NONNEGATIVE"
    return energy,bound,disposition


def energy_report(K,x,ref):
    dx=unchecked_energy(K,x-ref)
    base=unchecked_energy(K,ref)
    if "NEGATIVE_BEYOND_ROUNDING" in (dx[2],base[2]):
        check=dict(value=None,limit=LIMITS["field"]["velocity_energy"],verdict="FAIL")
    else:
        check=clause(np.sqrt(max(dx[0],0.))/max(1.,np.sqrt(max(base[0],0.))),LIMITS["field"]["velocity_energy"])
    return dict(**check,signed_delta=dx[0],rounding_bound=dx[1],classification=dx[2],
                signed_reference=base[0],reference_rounding_bound=base[1],reference_classification=base[2])


def run(out,r11,r12,s5,r15):
    reference=inputs(r11,r12)
    archived=load(sealed(r15,"rank_postflight_final.json",R15))
    rows={}
    for n in LIMITS["coverage"]["manufactured_cells"]:
        lay,Q,f,A,b,hashes=reference[n]
        nv,p,t=lay["nv"],lay["nv"]+lay["npres"],A.shape[0]-4
        fields=LIMITS["field"]
        options=LIMITS["operators"]
        inputs_by_order={}
        for q in LIMITS["quadrature"]["independent_orders"]:
            inputs_by_order[q]=(sparse.load_npz(sealed(r15,f"quadrature/A{n}_q{q}.npz",R15)),
                               np.load(sealed(r15,f"quadrature/b{n}_q{q}.npy",R15)))

        def blocks(ref,load_ref,x,rhs):
            err,_=block_errors(lay,ref,load_ref,x,rhs)
            return {**{k:dict(**v,**clause(v["normalized"],options["blocks"][k])) for k,v in err.items()},
                    "off_block":clause(structural_max(x-ref,nv,p,t),1e-12),
                    "off_block_reference":clause(structural_max(ref,nv,p,t),1e-12),
                    "off_block_independent":clause(structural_max(x,nv,p,t),1e-12)}

        rep=load(sealed(r15,f"quadrature/mesh{n}.json",R15))
        A24,b24=inputs_by_order[24]
        A20,b20=inputs_by_order[20]
        qlimit=LIMITS["quadrature"]["maximum_normalized_order_20_to_24_change"]
        change,_=block_errors(lay,A24,b24,A20,b20)
        same=refine(A.astype(np.longdouble),b,splu(A.tocsc(),permc_spec="MMD_AT_PLUS_A"))[0] if n==62 else np.load(
            sealed(r12,"G49_G49_refined.npy",R12))
        folder,base=("oracle",2) if n==62 else ("oracle_full",4)
        ref=np.load(sealed(s5,f"{folder}/{base}_state.npy",S5))
        M=sparse.load_npz(sealed(r11,f"s5_{n}/velocity_mass.npz",R11))
        M00=M[:-3,:-3]
        modes=np.vstack((-splu(M00.tocsc()).solve(M[:-3,-3:].toarray()),np.eye(3)))
        mode_mass=np.diag(modes.T@(M@modes))
        qscope={str(q):blocks(A,b,*inputs_by_order[q]) for q in inputs_by_order}
        ranks=[]
        for rank,tape in zip(LIMITS["coverage"]["ranks"],archived[str(n)]["ranks"],strict=True):
            x=np.loadtxt(sealed(r12,f"mpi/state_{base}_{rank}",R12))[:,2]
            if tape["rank"]!=rank or tape["operator_sha256"]!=hashes[0] or not all(h==hashes[0] for h in hashes):
                raise ValueError("RANK_SET_IDENTITY")
            delta=x[:nv]-ref[:nv]
            parts=(slice(0,nv-3),slice(nv-3,nv),slice(nv,p),slice(p,t),slice(t,None))
            coef={name:clause(np.linalg.norm(x[ix]-same[ix])/max(1.,np.linalg.norm(same[ix])),
                             LIMITS["same_operator"]["coefficient"])
                  for name,ix in zip(("Q2","rigid_rotations","pressure","trace","gauge"),parts,strict=True)}
            coef["velocity_combined"]=clause(tape["same_operator"]["original_velocity"],LIMITS["same_operator"]["coefficient"])
            mapped=dict(velocity_L2="velocity_L2",pressure_L2="pressure_L2",
                        normal_trace_L2="trace_L2",gauge_coefficients="gauge_multiplier_delta")
            checks={k:clause(tape[v],fields[k]) for k,v in mapped.items()}
            checks["velocity_energy"]=energy_report(A24[:nv,:nv],x[:nv],ref[:nv])
            inmapping=dict(DG="DG_delta",gauge_constraints="gauge")
            inv={k:clause(tape[inmapping.get(k,k)],limit) for k,limit in LIMITS["invariants"].items() if isinstance(limit,(int,float))}
            norms=[tape[k] for k in ("Q2_delta_L2","rotation_delta_L2","Q2_rotation_cross","cancellation_ratio")]
            denom=norms[0]**2+norms[1]**2
            reconstruction=(denom+norms[2])/max(denom,np.finfo(float).tiny)
            cancellation=dict(Q2=norms[0],rigid=norms[1],twice_cross=norms[2],recombined_ratio=norms[3],
                recombined_L2=float(norms[3]*np.sqrt(denom)),
                identity_defect_scaled=abs(reconstruction-norms[3]**2),
                mode_mass_quadratic=mode_mass.tolist(),mode_projection=(modes.T@(M@delta)).tolist(),
                archived_projection=tape["near_rotation_mode_coefficient_projection"],
                verdict="REPORT_ONLY" if np.isfinite(norms).all() and np.all(mode_mass>0) else "FAIL")
            ranks.append(dict(rank=rank,A_RHS_sha256=tape["operator_sha256"],rank_operator_identity="PASS",operator_clause_ref=f"{n}/all_ranks",
                field=checks,same_operator_coefficients=coef,same_operator_residual=clause(tape["frozen_residual"],LIMITS["same_operator"]["residual"]),
                invariants=inv,cancellation=cancellation,historical_S5_velocity=clause(
                    tape["original_S5_coefficients"]["original_velocity"],LIMITS["historical"]["threshold"])))
        rows[n]=dict(coverage={str(x["order"]):{"cells":x["cells"],"faces":x["faces"],"verdict":
                    "PASS" if x["cells"]==n and x["faces"]=={62:54,496:216}[n] else "FAIL"} for x in rep["cases"]},
                    all_ranks=qscope,S5_q24_blocks=blocks(Q,f,A24,b24),
                    order20_24=clause(max(x["normalized"] for x in change.values()),qlimit),ranks=ranks)
    def failures(value):
        if isinstance(value,dict):
            return value.get("verdict")=="FAIL" or any(failures(v) for k,v in value.items() if k!="historical_S5_velocity")
        return isinstance(value,list) and any(failures(v) for v in value)
    output=dict(proposal_sha256=digest(PROPOSAL),active=False,scalability_qualified=False,
                historical_S5={"verdict":"FAIL","threshold":LIMITS["historical"]["threshold"]},
                historical_S5_unchanged=True,equivalence_review_status="FAIL" if failures(rows) else "PASS_EVIDENCE_ONLY",
                shared_with_S5=["AMR atlas and DOF ordering","Q2/Q1 basis evaluator","hanging restrictions and trace lift","sparse scatter"],
                independent=["Gauss nodes and weights","analytic radial Jacobian","BLAS contractions and loads"],meshes=rows)
    with out.open("x") as fh:
        json.dump(output,fh,indent=2,allow_nan=False)
        fh.write("\n")


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
