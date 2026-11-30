"""Audit the new FGMRES vector against original equations and archived metrics."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/x) for x in ("r6_t0_r13","r6_t0_r12","r6_t0_r16")]
from accuracy import components, petsc
from certificate import unchecked_energy
from gravity import digest, load, sealed
from postflight import AUDIT, read_state

PIN = load(HERE/"solver_contract.json")
R11 = "58b3ad08d1e741b84fbfedd6943f4849862cc8d2d9fec064baf7509e784dcd82"
S5 = "3875a7ed6d69e8af3df8f58263ced432faad703c7c81eea74031aa5c54f5aea3"


def weighted(x, ref, metric):
    err, _, status = unchecked_energy(metric, x - ref)
    norm, _, ref_status = unchecked_energy(metric, ref)
    if "NEGATIVE_BEYOND_ROUNDING" in (status, ref_status):
        raise ValueError("INDEFINITE_AUDIT_METRIC")
    return float(np.sqrt(max(0., err)) / max(1., np.sqrt(max(0., norm))))


def postflight(folder, r11, r12, r13, r15, oracle, phase, *, base=4, rank=4):
    cells, oracle_folder = {2:(62,"oracle"),4:(496,"oracle_full")}[base]
    source = sealed(r12, f"mpi/state_{base}_{rank}.petsc", PIN["R12_manifest"])
    A, b = petsc(source)
    raw = read_state(folder/"fgmres.state", A.shape[0])
    residual = A.astype(np.longdouble) @ raw.astype(np.longdouble) - b
    dump = folder/"audit_input.txt"
    if phase == "prepare":
        with dump.open("x") as stream:
            np.savetxt(stream, np.column_stack((np.zeros_like(b), b, raw, residual)), fmt="%.17g")
        return
    if base == 4:
        ref = np.load(sealed(r12,"G49_G49_refined.npy",PIN["R12_manifest"])).astype(float)
    else:
        from accuracy import refine
        ref = refine(A.astype(np.longdouble),b,splu(A.tocsc(),permc_spec="MMD_AT_PLUS_A"))[0].astype(float)
    hist = np.load(sealed(oracle, f"{oracle_folder}/{base}_state.npy", S5))
    dg = load(sealed(oracle, f"{oracle_folder}/{base}.json", S5))["DG_residual"]
    layout = load(sealed(r11, f"s5_{cells}/layout.json", R11))
    nv, p, g = layout["nv"], layout["nv"] + layout["npres"], len(b)-4
    M, P, T = [sparse.load_npz(sealed(r11,f"s5_{cells}/{name}.npz",R11))
               for name in ("velocity_mass","pressure_mass","trace_L2_mass")]
    K = sparse.load_npz(sealed(r15,f"quadrature/A{cells}_q24.npz",PIN["R15_manifest"]))[:nv,:nv]
    native = dict(zip(AUDIT, map(float,np.loadtxt(dump.with_suffix(".txt.audit"))), strict=True))
    limits = load(HERE.parent/"r6_t0_r14/g49_equivalence_proposed.json")
    indices = {"Q2":slice(0,nv-3),"rotation":slice(nv-3,nv),"pressure":slice(nv,p),
               "trace":slice(p,g),"gauge":slice(g,None)}
    metrics = {}
    def grade(key, val, lim):
        val = float(val)
        metrics[key] = dict(value=val, limit=lim, verdict="PASS" if np.isfinite(val) and val <= lim else "FAIL")
    grade("residual_original", np.linalg.norm(residual)/np.linalg.norm(b), PIN["true_residual_max"])
    for key, sl in indices.items():
        grade("same_operator_"+key, np.linalg.norm(raw[sl]-ref[sl])/max(1.,np.linalg.norm(ref[sl])),
              limits["same_operator"]["coefficient"])
    grade("same_operator_velocity_joint", components(raw,ref,nv)["original_velocity"], limits["same_operator"]["coefficient"])
    for tag, comparator in (("archived_S5",hist),("same_operator",ref)):
        for field, a, end, mat in (("velocity_L2",0,nv,M),("velocity_energy",0,nv,K),
                                   ("pressure_L2",nv,p,P),("normal_trace_L2",p,g,T)):
            grade(tag+"_"+field, weighted(raw[a:end],comparator[a:end],mat),limits["field"][field])
        grade(tag+"_gauge_coefficients",np.linalg.norm(raw[g:]-comparator[g:])/max(1.,np.linalg.norm(comparator[g:])),
              limits["field"]["gauge_coefficients"])
    inv = limits["invariants"]
    for field in ("force","moment","work","net_force"):
        grade(field,native[field],inv[field])
    grade("kernel",np.linalg.norm(A[:nv,nv-3:nv].data)/np.linalg.norm(A.data),inv["kernel"])
    grade("gauge_constraints",np.linalg.norm(residual[g:])/max(1.,np.linalg.norm(b)),inv["gauge_constraints"])
    grade("DG",abs(native["DG"]-dg),inv["DG"])
    reference = load(sealed(r13,"resume/postflight/postflight.json",PIN["R13_manifest"]))
    report = load(folder/"fgmres.json")
    supervisor = load(folder/"RUN_EXIT.json")
    if report["reason"] <= 0 or report["iterations"] > PIN["iterations"] or supervisor["exit_code"] or supervisor["remaining"]:
        verdict="FAIL_SOLVER_OR_BUDGET"
    else:
        verdict="PASS_BOUNDED_FGMRES" if all(row["verdict"]=="PASS" for row in metrics.values()) else "FAIL_POSTFLIGHT"
    result = dict(verdict=verdict, metrics=metrics, native=native, solver=report,
                  peak_PSS_bytes=supervisor["peak_aggregate_pss_observed_bytes"], wall_s=supervisor["wall_s"],
                  operator_sha256=digest(source), history_S5=dict(verdict="FAIL",threshold=1e-10,
                    raw_velocity_S5=components(raw,hist,nv)["original_velocity"]), MINRES_SPD="UNPROVEN",
                  exact_pressure_rational={k:{"residual":v["relative_residual"], "mechanical_pass":v["mechanical_pass"]}
                                            for k,v in reference["cases"].items()})
    with (folder/"postflight.json").open("x") as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    postflight(*(Path(arg).resolve() for arg in sys.argv[1:-1]),sys.argv[-1])
