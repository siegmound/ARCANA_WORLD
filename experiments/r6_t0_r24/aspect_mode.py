"""Decompose the archived pressure shift on the original constrained equations."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.sparse.linalg import norm as sparse_norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r23"))
from aspect_cycles import assemble, constraint, local_cycles


def audit(case):
    out = case / "output"

    def load(name):
        return np.loadtxt(out / f"G46_s0_r0_{name}.dat", ndmin=2)

    state = load("STATE")
    stokes = state[state[:, 1] < 4]
    ids = stokes[:, 0].astype(int)
    pressure = stokes[:, 1] == 3
    assert np.array_equal(ids, np.arange(len(ids)))
    transform, free, lift = constraint(load("C"), ids)
    cells = {line.split()[0] for line in (out / "G45_s0_r0_CELLS.dat").read_text().splitlines()}
    cycle = local_cycles(out / "r22_0_cells.dat", cells, len(state))[-1]
    full, body = assemble(cycle, len(state))
    matrix = full[ids][:, ids]
    reduced = transform.T @ matrix @ transform
    with (out / "r23_cycle_1_state.dat").open() as stream:
        step, time, cycle_id, scale, *_ = map(float, stream.readline().split())
        pre = np.loadtxt(stream)
    assert (step, time, cycle_id) == (0, 0, 1)
    post = stokes[:, 5]
    mode = pressure.astype(float)
    reduced_mode = mode[free]
    original_rhs = np.linalg.norm(body)

    def norm(v):
        return float(np.linalg.norm(v))

    def scaled(v):
        return np.where(pressure, v / scale, v)

    mode_defect = norm(transform @ reduced_mode - mode)
    shift = float(np.mean((post - pre)[pressure]))
    observed = transform.T @ ((matrix @ scaled(post) - body[ids]) - (matrix @ scaled(pre) - body[ids]))
    predicted = (shift / scale) * (reduced @ reduced_mode)
    tol = json.loads((HERE / "contract.json").read_text())["aspect"]["decomposition_tolerance_over_volume_rhs"]
    assert mode_defect < tol
    assert norm(scaled(pre) - (transform @ scaled(pre)[free] + lift)) < tol
    assert norm(observed - predicted) / original_rhs < tol
    assembled_volume = matrix @ mode
    def flux(name):
        raw = load(name)
        v = np.zeros(len(stokes))
        assert np.array_equal(raw[:, 0].astype(int), ids[~pressure])
        v[~pressure] = raw[:, 1] * (scale / 10.)
        return v

    def summary(v):
        projected = transform.T @ v
        return {"raw_l2": norm(v), "free_l2": norm(projected),
                "free_delta_from_native_l2": norm(transform.T @ (v - assembled_volume))}

    comparisons = {}
    for q in (3, 5, 7):
        volume = flux(f"PV{q}")
        boundary = flux(f"PS{q}")
        comparisons[str(q)] = {
            "volume": summary(volume), "outer_boundary": summary(boundary),
            "volume_minus_exterior": summary(volume - boundary),
        }
        if q in (3, 7):
            faces = flux(f"PSALL{q}")
            inside = flux(f"PSINT{q}")
            comparisons[str(q)].update(all_oriented_faces=summary(faces), interior_oriented_faces=summary(inside),
                                       face_split_defect=norm(faces - inside - boundary),
                                       mapped_divergence_defect=summary(volume - faces))
    order = np.argsort(abs(transform.T @ assembled_volume))[-8:][::-1]
    actual = reduced @ reduced_mode
    nonzeros = []
    for row in order:
        dof = int(ids[free[row]])
        incident = [cell for cell, (dofs, _, _) in sorted(cycle.items()) if dof in dofs]
        nonzeros.append({"dof": dof, "xyz": stokes[dof, 2:5].tolist(), "incident_cells": incident,
                         "native_free_action": float(actual[row])})
    return {
        "mode": "One unit solver-coordinate pressure, homogeneous with respect to the affine lift.",
        "surface_normalized_historical": "FAIL", "external_threshold": 1e-6,
        "affine_mode_defect": mode_defect, "pressure_scale_Pa": scale, "observed_surface_shift_Pa": shift,
        "pressure_scalar_spread_Pa": float(np.max(abs((post - pre)[pressure] - shift))),
        "pre_normalization_original_residual": norm(transform.T @ (matrix @ scaled(pre) - body[ids])) / original_rhs,
        "post_normalization_original_residual": norm(transform.T @ (matrix @ scaled(post) - body[ids])) / original_rhs,
        "observed_delta_over_frozen_rhs": norm(observed) / original_rhs,
        "prediction_error_over_frozen_rhs": norm(observed - predicted) / original_rhs,
        "predicted_pressure_block_l2": norm(predicted[pressure[free]]),
        "native_uncondensed": summary(assembled_volume),
        "native_condensed_relative_action": norm(actual) / (sparse_norm(reduced) * norm(reduced_mode)),
        "native_gauss3_action_difference_l2": norm(assembled_volume - flux("PV3")),
        "quad_by_order": comparisons, "largest_free_entries": nonzeros,
    }


if __name__ == "__main__":
    report = audit(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
