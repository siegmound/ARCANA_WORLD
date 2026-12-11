"""Independently reconstruct the Gauss-5 and Gauss-7 mapped Stokes operators."""
import importlib.util
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import norm as sparse_norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r23"))
from aspect_cycles import assemble, constraint, local_cycles
from aspect_live import audit as native_live

DENOMINATOR = 158.19949551155824


def matrix_rhs(out, prefix, size, scale):
    def arr(name):
        return np.loadtxt(out / f"{prefix}_{name}.dat", ndmin=2)
    km, b, loads = map(arr, ("KM", "B", "ACTION"))
    rows = np.r_[km[:, 0], b[:, 0], b[:, 1]].astype(int)
    cols = np.r_[km[:, 1], b[:, 1], b[:, 0]].astype(int)
    vals = np.r_[km[:, 2], scale * b[:, 2], scale * b[:, 2]]
    matrix = sparse.coo_matrix((vals, (rows, cols)), shape=(size, size)).tocsr()
    rhs = np.zeros(size)
    rhs[loads[:, 0].astype(int)] = loads[:, 1]
    return matrix, rhs, int(arr("SUMMARY")[0, 3])


def relative(d, base):
    return float(sparse_norm(d) / max(sparse_norm(base), 1e-300))


def audit(case, vector_output):
    out = case / "output"
    ref5, ref7 = "G46_s0_r0", "R27_Q7_s0_r0"
    state = np.loadtxt(out / f"{ref5}_STATE.dat")
    stokes = state[state[:, 1] < 4]
    ids = stokes[:, 0].astype(int)
    pressure = stokes[:, 1] == 3
    cells = {line.split()[0] for line in (out / "G45_s0_r0_CELLS.dat").read_text().splitlines()}
    if len(cells) != 96 or (out / "r22_0_registration.dat").read_text().split() != ["1", "0"]:
        raise ValueError("Geometry or native observer drift")
    transform, free, lift = constraint(np.loadtxt(out / f"{ref5}_C.dat", ndmin=2), ids)
    native = native_live(case)
    last = native["cycles"][-1]
    scale = last["pressure_scaling"]
    origins = {k: matrix_rhs(out, label, len(state), scale) for k, label in ((5, ref5), (7, ref7))}
    K5, b5, n5 = origins[5]
    K7, b7, n7 = origins[7]
    if (n5, n7) != (125, 343):
        raise ValueError("Mapped quadrature observer orders changed")
    native_matrix, native_rhs = assemble(local_cycles(out / "r22_0_cells.dat", cells, len(state))[-1], len(state))
    pre = np.loadtxt(out / "r23_cycle_1_state.dat", skiprows=1)
    post = stokes[:, 5]
    block = pressure[free]
    constant = block.astype(float)
    reports = {}
    vectors = {}
    for q, (full, rhs, _) in origins.items():
        k = full[ids][:, ids]
        condensed = (transform.T @ k @ transform).tocsr()
        f = transform.T @ (rhs[ids] - k @ lift)
        gauge = {"right_pressure_constant_relative": float(np.linalg.norm(condensed @ constant) /
                 (sparse_norm(condensed) * np.linalg.norm(constant))),
                 "left_pressure_constant_relative": float(np.linalg.norm(condensed.T @ constant) /
                 (sparse_norm(condensed) * np.linalg.norm(constant))),
                 "compatibility_relative": float(abs(constant @ f) / (np.linalg.norm(constant) * np.linalg.norm(f)))}
        def residual(field, name):
            u = field.copy()
            u[pressure] /= scale
            res = k @ u - rhs[ids]
            constrained = transform.T @ res
            vectors[f"q{q}_{name}_all"] = res
            vectors[f"q{q}_{name}_free"] = constrained
            return {"aggregate": float(np.linalg.norm(constrained) / DENOMINATOR),
                    "velocity": float(np.linalg.norm(constrained[~block]) / DENOMINATOR),
                    "pressure": float(np.linalg.norm(constrained[block]) / DENOMINATOR),
                    "constraint_defect": float(np.linalg.norm(u - transform @ u[free] - lift) / np.linalg.norm(u))}
        reports[str(q)] = {"residual_pre": residual(pre, "pre"),
                           "residual_final": residual(post, "post"), "gauge": gauge}
    np.savez(vector_output, ids=ids, free_ids=ids[free], pre_datum=pre, final=post, **vectors)
    def face(prefix, name):
        values = np.loadtxt(out / f"{prefix}_{name}.dat")
        z = np.zeros(len(state))
        z[values[:, 0].astype(int)] = values[:, 1]
        return transform.T @ z[ids]
    volume_face = {str(q): float(np.linalg.norm(face(ref5, f"PV{q}") - face(ref5, "PSALL7")))
                   for q in (5, 7)}
    trace_mod = HERE.parent / "r6_thermo_provider_pilot_v1/g45_distributed_cbf_v1/audit.py"
    spec = importlib.util.spec_from_file_location("r27_trace", trace_mod)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    specpath = case / "CASE_SPEC.json"
    if not specpath.exists():
        specpath.write_text(json.dumps({"name": "R27_Gauss5", "family": "analytic", "ranks": 1,
            "base_refinement": 1, "adaptive_cycles": 0, "synthetic_time": 0, "gauge": "no datum"}) + "\n")
    trace, _ = module.evaluate(case)
    txt = (case / "STDOUT.txt").read_text()
    errors = [float(v) for v in re.findall(r"Errors u_L1, p_L1, u_L2, p_L2 topo_L2: ([^\n]+)", txt)[-1].split(",")]
    operator = {"native_vs_Q5_matrix": relative(native_matrix - K5, K5),
                "native_vs_Q5_rhs": float(np.linalg.norm(native_rhs - b5) / DENOMINATOR),
                "Q5_vs_Q7_matrix": relative(K5 - K7, K7),
                "Q5_vs_Q7_rhs": float(np.linalg.norm(b5 - b7) / DENOMINATOR),
                "live_condensed_matrix": last["live_condensed_matrix_relative"]}
    pars = {"native_independent_parity": 1e-10, "gauge_and_compatibility": 1e-10,
            "projected_volume_face_norm": 1e-10, "historical_external_residual": 1e-6}
    reconcile = all(operator[k] <= pars["native_independent_parity"]
                    for k in ("native_vs_Q5_matrix", "native_vs_Q5_rhs", "live_condensed_matrix"))
    equilibrium = (trace["screen_pass"] and max(volume_face.values()) <= 1e-10 and reconcile and
        all(max(r["gauge"].values()) <= 1e-10 and
            max(r["residual_pre"]["constraint_defect"], r["residual_final"]["constraint_defect"]) <= 1e-10 and
            max(r["residual_pre"]["aggregate"], r["residual_final"]["aggregate"]) <= 1e-6
            for r in reports.values()))
    return {"verdict": "PASS_R27_UNIFORM_Q5_WITH_Q7_REFERENCE" if equilibrium else "FAIL_R27_UNIFORM_Q5_QUALIFICATION",
            "R26_certificate_retained": "PASS_R26_MANUFACTURED_UNIFORM_NO_DATUM_ONLY",
            "historical_surface_normalization": "FAIL", "geometry_cells": 96, "scope": "manufactured only",
            "comparator": reports, "operator": operator, "tolerances": pars, "volume_face_free_norm": volume_face,
            "trace_and_mechanics": trace, "manufactured_error_uL1_pL1_uL2_pL2_topoL2": errors,
            "fixed_R26_denominator": DENOMINATOR, "native_Q5_rhs_norm": float(np.linalg.norm(b5)),
            "nullspace": "Constant pressure mode tested on the full constrained equations. No elimination; uniqueness is not established.",
            "pressure_scaling_Pa": scale, "AMR_MPI_restart_admitted": False}


if __name__ == "__main__":
    case, output, vectors = map(Path, sys.argv[1:])
    report = audit(case, vectors)
    with output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
