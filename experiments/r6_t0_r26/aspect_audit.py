"""Verify the R26 pressure-datum test with the historical operator and face traces."""
import importlib.util
import json
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import norm as sparse_norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r23"))
from aspect_cycles import assemble, constraint, local_cycles
from aspect_live import audit as previous_live_audit


def audit(case, reference, vectors):
    out = case / "output"
    ref = reference / "output"
    live_audit = previous_live_audit(case)
    state = np.loadtxt(out / "G46_s0_r0_STATE.dat", ndmin=2)
    stokes = state[state[:, 1] < 4]
    ids = stokes[:, 0].astype(int)
    pressure = stokes[:, 1] == 3
    c = np.loadtxt(out / "G46_s0_r0_C.dat", ndmin=2)
    transform, free, lift = constraint(c, ids)
    cells = {line.split()[0] for line in (out / "G45_s0_r0_CELLS.dat").read_text().splitlines()}
    curr_full, curr_rhs = assemble(local_cycles(out / "r22_0_cells.dat", cells, len(state))[-1], len(state))
    ref_full, ref_rhs = assemble(local_cycles(ref / "r22_0_cells.dat", cells, len(state))[-1], len(state))
    k = curr_full[ids][:, ids]
    pre = np.loadtxt(out / "r23_cycle_1_state.dat", skiprows=1)
    post = stokes[:, 5]
    scale = live_audit["cycles"][-1]["pressure_scaling"]
    denominator = np.linalg.norm(curr_rhs)

    def evaluate(field):
        scaled = field.copy()
        scaled[pressure] /= scale
        uncondensed = k @ scaled - curr_rhs[ids]
        condensed = np.asarray(transform.T @ uncondensed)
        defect = np.linalg.norm(scaled - transform @ scaled[free] - lift) / max(1., np.linalg.norm(scaled))
        return uncondensed, condensed, defect

    before, before_free, cb = evaluate(pre)
    after, after_free, ca = evaluate(post)
    np.savez(vectors, dof_ids=ids, free_dof_ids=ids[free], pressure_mask=pressure,
             pre_datum=pre, final=post, pre_datum_uncondensed_residual=before,
             pre_datum_free_residual=before_free, final_uncondensed_residual=after,
             final_free_residual=after_free)
    delta = post - pre
    delta[pressure] /= scale
    delta_error = np.linalg.norm(after_free - before_free - transform.T @ (k @ delta)) / denominator
    fd = np.loadtxt(out / "G45_s0_r0_FACES.dat", usecols=range(3, 35))
    surface = fd[fd[:, 0] == 1]
    weight = surface[:, 1]
    rp = surface[:, 29]  # 2 + 6 + 18 + 3 preceding numeric columns.
    reference_face = np.loadtxt(ref / "G45_s0_r0_FACES.dat", usecols=range(3, 35))
    native_trace = np.linalg.norm(fd[:, 14:17] - fd[:, 11:14]) / np.linalg.norm(fd[:, 11:14])
    trace_same = np.linalg.norm(fd[:, 8:11] - reference_face[:, 8:11]) / np.linalg.norm(reference_face[:, 8:11])
    gauss7_interior = np.loadtxt(out / "G46_s0_r0_PSINT7.dat")
    exterior = np.loadtxt(out / "G46_s0_r0_PS7.dat")
    exterior_action = np.zeros(len(state))
    exterior_action[exterior[:, 0].astype(int)] = exterior[:, 1]
    surface_stats = {"samples": len(surface), "area_m2": weight.sum(), "min_Pa": rp.min(),
                     "max_Pa": rp.max(), "area_weighted_mean_Pa": weight @ rp / weight.sum()}
    last = live_audit["cycles"][-1]
    identities = {
        "operator_vs_R23_relative": sparse_norm(curr_full - ref_full) / sparse_norm(ref_full),
        "body_rhs_vs_R23_relative": np.linalg.norm(curr_rhs - ref_rhs) / np.linalg.norm(ref_rhs),
        "live_condensed_parity_relative": last["live_condensed_matrix_relative"],
        "pre_datum_affine_defect_relative": cb, "final_affine_defect_relative": ca,
        "residual_delta_replay_relative": delta_error,
        "native_face_trace_projection_relative": native_trace,
        "velocity_trace_vs_R23_relative": trace_same,
        "interior_gauss7_raw_action_norm": np.linalg.norm(gauss7_interior[:, 1]),
        "exterior_constrained_action_norm": np.linalg.norm(transform.T @ exterior_action[ids]),
    }
    legacy = last["pre_datum_original"], last["post_datum_original"]
    if (out / "r22_0_registration.dat").read_text().split() != ["1", "0"] or len(cells) != 96:
        raise ValueError("Unexpected cells or native registration")
    if abs(denominator - 158.19949551155824) > 1e-10:
        raise ValueError("Original residual denominator changed")
    oracle_dir = HERE.parent / "r6_thermo_provider_pilot_v1/g45_distributed_cbf_v1"
    spec = importlib.util.spec_from_file_location("r26_g45_trace_audit", oracle_dir / "audit.py")
    trace_audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(trace_audit)
    fixture = {"name": "R26_native_uniform", "family": "analytic", "ranks": 1,
               "base_refinement": 1, "adaptive_cycles": 0, "synthetic_time": 0,
               "gauge": "Pressure normalization = no"}
    (case / "CASE_SPEC.json").write_text(json.dumps(fixture) + "\n")
    trace_state, _ = trace_audit.evaluate(case)
    pass_gates = (trace_state["screen_pass"] and max(identities.values()) <= 1e-10 and
                  max(item["aggregate"] for item in legacy) <= 1e-6)
    return {
        "verdict": "PASS_R26_MANUFACTURED_UNIFORM_NO_DATUM_ONLY" if pass_gates else "FAIL_R26_ORIGINAL_GATE",
        "scope": "96 uniform manufactured cells, one rank, time zero, no physical absolute-pressure authority",
        "original_denominator": denominator, "original_residual_gate": 1e-6,
        "pre_datum_original": legacy[0], "final_original": legacy[1], "identities": identities,
        "live_native_cycles": live_audit["cycles"], "R22_trace_and_mechanical_replay": trace_state,
        "surface_pressure_GLL_statistics": surface_stats,
        "pressure_scale_Pa": scale, "data_retained_raw": True,
        "surface_normalized_historical": "FAIL", "AMR_MPI_restart_admitted": False,
    }


if __name__ == "__main__":
    case, reference, output, vectors = map(Path, sys.argv[1:])
    report = audit(case, reference, vectors)
    with output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
