"""Reconstruct the archived uniform R22 passes, preserving its residual gate."""
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import norm as sparse_norm, splu

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_thermo_provider_pilot_v1/g46_constrained_gauge_v1"))
from oracle import constraint

CONTRACT = json.loads((HERE / "contract.json").read_text())["aspect"]


def local_cycles(path, expected, size):
    cycles = []
    current = {}
    with path.open() as stream:
        for line in stream:
            kind, cell, count, payload = line.split(maxsplit=3)
            values = np.fromstring(payload, sep=" ")
            if (kind != "cell" or cell not in expected or cell in current or int(count) != 89
                    or values.size != 89 * 91 or not np.isfinite(values).all()):
                raise ValueError(f"Unresolved archive cycle at {cell}")
            ids = values[:89].astype(int)
            if (not np.array_equal(ids, values[:89]) or len(set(ids)) != 89
                    or ids.min() < 0 or ids.max() >= size):
                raise ValueError(f"Invalid local DOF map at {cell}")
            current[cell] = (ids, values[89:178], values[178:])
            if current.keys() == expected:
                cycles.append(current)
                current = {}
    if current or len(cycles) != 2:
        raise ValueError("Expected two complete contiguous single-owner traversals")
    return cycles


def assemble(cycle, size):
    rows, cols, values = [], [], []
    rhs = np.zeros(size)
    for _, (ids, load, matrix) in sorted(cycle.items()):
        rows.extend(np.repeat(ids, len(ids)))
        cols.extend(np.tile(ids, len(ids)))
        values.extend(matrix)
        np.add.at(rhs, ids, load)
    return sparse.coo_matrix((values, (rows, cols)), shape=(size, size)).tocsr(), rhs


def audit(case):
    output = case / "output"

    def load(name):
        return np.loadtxt(output / f"G46_s0_r0_{name}.dat", ndmin=2)

    log = (case / "STDOUT.txt").read_text()
    if [int(x) for x in re.findall(r"AMG\)\.\.\. (?:\d+)\+(\d+) iterations", log)] != [17, 0]:
        raise ValueError("Unexpected archived solve sequence")
    if (output / "r22_0_registration.dat").read_text().split() != ["1", "0"]:
        raise ValueError("Unexpected native assembler registration")
    state = load("STATE")
    ids = state[state[:, 1] < 4, 0].astype(int)
    stokes = state[state[:, 1] < 4]
    pressure = stokes[:, 1] == 3
    scale = load("SUMMARY")[0, 4]
    u = stokes[:, 5].copy()
    u[pressure] /= scale
    transform, free, lift = constraint(load("C"), ids)
    p_free = pressure[free]
    gauge = p_free.astype(float)
    expected = {line.split()[0] for line in (output / "G45_s0_r0_CELLS.dat").read_text().splitlines()}
    cycles = local_cycles(output / "r22_0_cells.dat", expected, len(state))
    if any(not np.array_equal(cycles[0][key][0], cycles[1][key][0]) for key in expected):
        raise ValueError("Local DOF identity changed")
    km, b, action = (load(name) for name in ("KM", "B", "ACTION"))
    rows = np.r_[km[:, 0], b[:, 0], b[:, 1]].astype(int)
    cols = np.r_[km[:, 1], b[:, 1], b[:, 0]].astype(int)
    coeff = np.r_[km[:, 2], scale * b[:, 2], scale * b[:, 2]]
    oracle = sparse.coo_matrix((coeff, (rows, cols)), shape=(len(state), len(state))).tocsr()
    body = np.zeros(len(state))
    body[action[:, 0].astype(int)] = action[:, 1]
    result = []
    previous = None
    tol = CONTRACT["operator_tolerance"]
    for cycle in cycles:
        full, rhs = assemble(cycle, len(state))
        matrix = full[ids][:, ids]
        condensed = (transform.T @ matrix @ transform).tocsc()
        effective_rhs = transform.T @ (rhs[ids] - matrix @ lift)
        denominator = np.linalg.norm(rhs)
        null = np.linalg.norm(condensed @ gauge) / (sparse_norm(condensed) * np.linalg.norm(gauge))
        left_null = np.linalg.norm(condensed.T @ gauge) / (sparse_norm(condensed) * np.linalg.norm(gauge))
        compatibility = abs(gauge @ effective_rhs) / (np.linalg.norm(gauge) * np.linalg.norm(effective_rhs))
        exact_constant_gauge = bool(max(null, left_null) <= tol)
        if exact_constant_gauge and compatibility > tol:
            raise ValueError("Incompatible RHS for constant pressure gauge")
        keep = np.ones(len(free), dtype=bool)
        if exact_constant_gauge:
            keep[np.flatnonzero(p_free)[0]] = False
        lu = splu(condensed[keep][:, keep].tocsc())
        pivots = np.abs(lu.U.diagonal())
        if pivots.min() <= np.finfo(float).eps * pivots.max() * len(pivots):
            raise ValueError("Exported solve is numerically singular")
        direct = np.zeros(len(free))
        direct[keep] = lu.solve(effective_rhs[keep])
        delta = u[free] - direct

        def residual(value):
            defect = transform.T @ (matrix @ value - rhs[ids])
            return {key: float(np.linalg.norm(defect[mask]) / denominator)
                    for key, mask in (("aggregate", slice(None)), ("velocity", ~p_free), ("pressure", p_free))}

        result.append({
            "matrix_relative_to_G46": sparse_norm(full - oracle) / sparse_norm(oracle),
            "rhs_relative_to_G46": np.linalg.norm(rhs - body) / np.linalg.norm(body),
            "matrix_delta_previous_nnz": None if previous is None else int((full - previous[0]).count_nonzero()),
            "rhs_delta_previous_norm": None if previous is None else np.linalg.norm(rhs - previous[1]),
            "condensed_matrix_delta_previous_nnz": None if previous is None else int((condensed - previous[2]).count_nonzero()),
            "condensed_rhs_delta_previous_norm": None if previous is None else np.linalg.norm(effective_rhs - previous[3]),
            "null_relative": null, "left_null_relative": left_null, "rhs_gauge_compatibility": compatibility,
            "exact_constant_gauge": exact_constant_gauge,
            "min_max_pivot_ratio": pivots.min() / pivots.max(),
            "native_minus_direct_mean_scaled_pressure": delta[p_free].mean(),
            "unit_scaled_pressure_shift_relative": np.linalg.norm(condensed @ gauge) / denominator,
            "native_relative_with_direct_mean_pressure": residual(u - transform @ (gauge * delta[p_free].mean())),
            "native_relative": residual(u), "direct_relative": residual(transform @ direct + lift),
            "native_vs_direct_velocity_relative": np.linalg.norm(delta[~p_free]) / np.linalg.norm(direct[~p_free]),
            "native_vs_direct_pressure_datum_aligned_relative": np.linalg.norm(delta[p_free] - delta[p_free].mean()) / np.linalg.norm(direct[p_free] - direct[p_free].mean()),
            "rhs_norm": denominator, "condensed_lifted_rhs_norm": np.linalg.norm(effective_rhs),
        })
        previous = full, rhs, condensed, effective_rhs
    return {"cells": len(expected), "stokes_dofs": len(ids), "free_velocity": int((~p_free).sum()),
            "free_pressure": int(p_free.sum()), "affine_lift_norm": np.linalg.norm(lift),
            "state_constraint_defect": np.linalg.norm(u - transform @ u[free] - lift),
            "postprocess_pressure_scaling": scale, "per_cycle_scale_logged": False,
            "cycle_state": "Final timestep-0 G46 postprocess state after second solve, no separate first-cycle state",
            "historical_gate": CONTRACT["original_residual_gate"], "passes": result}


if __name__ == "__main__":
    report = audit(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
