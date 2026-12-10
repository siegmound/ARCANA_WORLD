"""Compare the live condensed ASPECT matrix and pre/post-datum vectors."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import norm as sparse_norm

from aspect_cycles import CONTRACT, assemble, constraint, local_cycles


def audit(case):
    out = case / "output"
    archive = np.loadtxt(out / "G46_s0_r0_STATE.dat", ndmin=2)
    stokes = archive[archive[:, 1] < 4]
    ids = stokes[:, 0].astype(int)
    pressure = stokes[:, 1] == 3
    if not np.array_equal(ids, np.arange(len(ids))):
        raise ValueError("Unexpected native Stokes block order")
    transform, free, lift = constraint(np.loadtxt(out / "G46_s0_r0_C.dat", ndmin=2), ids)
    cells = {line.split()[0] for line in (out / "G45_s0_r0_CELLS.dat").read_text().splitlines()}
    cycles = local_cycles(out / "r22_0_cells.dat", cells, len(archive))
    velocity_count = int((~pressure).sum())
    p_free = pressure[free]
    observations = []
    for index, local in enumerate(cycles):
        prefix = out / f"r23_cycle_{index}"
        with Path(str(prefix) + "_state.dat").open() as stream:
            step, time, cycle, scale, iterations, final, target = map(float, stream.readline().split())
            live = np.loadtxt(stream)
        if (step, time, cycle) != (0, 0, index) or live.shape != (len(ids),):
            raise ValueError("Live cycle/clock/state mismatch")
        native = np.loadtxt(str(prefix) + "_matrix.dat", ndmin=2)
        offsets = np.array([0, velocity_count])
        nrow = native[:, 2].astype(int) + offsets[native[:, 0].astype(int)]
        ncol = native[:, 3].astype(int) + offsets[native[:, 1].astype(int)]
        condensed_native = sparse.coo_matrix((native[:, 4], (nrow, ncol)), shape=(len(ids), len(ids))).tocsr()
        assembled, raw_rhs = assemble(local, len(archive))
        k = assembled[ids][:, ids]
        condensed = (transform.T @ k @ transform).tocsr()
        applicable = condensed_native[free][:, free]
        defect = sparse_norm(applicable - condensed) / sparse_norm(condensed)

        def residual(physical):
            scaled = physical.copy()
            scaled[pressure] /= scale
            projected = transform.T @ (k @ scaled - raw_rhs[ids])
            return {key: float(np.linalg.norm(projected[mask]) / np.linalg.norm(raw_rhs)) for key, mask
                    in (("aggregate", slice(None)), ("velocity", ~p_free), ("pressure", p_free))}

        record = {"cycle": index, "timestep": int(step), "time_s": time, "pressure_scaling": scale,
                  "native_solver_iterations": int(iterations), "solver_control_final_absolute": final,
                  "solver_control_tolerance_absolute": target,
                  "live_condensed_matrix_relative": defect, "pre_datum_original": residual(live),
                  "volume_rhs_norm": np.linalg.norm(raw_rhs)}
        if index == len(cycles) - 1:
            archived = stokes[:, 5]
            shift = archived[pressure] - live[pressure]
            record.update(post_datum_original=residual(archived), surface_datum_shift_Pa=float(shift.mean()),
                          surface_datum_shift_max_nonuniform_Pa=float(np.max(abs(shift - shift.mean()))),
                          velocity_change_during_postsolve=float(np.linalg.norm(archived[~pressure] - live[~pressure])))
        observations.append(record)
    last = observations[-1]
    matches = (len(cells) == 96 and last["live_condensed_matrix_relative"] <= CONTRACT["operator_tolerance"]
               and abs(last["post_datum_original"]["aggregate"] - 3.176522264376621e-6) <= 1e-10)
    gate = CONTRACT["original_residual_gate"]
    return {"cycles": observations, "observed_control_reproduces_R22": matches,
            "original_gate": gate, "post_datum_original_pass": last["post_datum_original"]["aggregate"] <= gate,
            "tighter_authorized_by_contract": bool(matches and last["pre_datum_original"]["aggregate"] > gate
                                                   and abs(last["surface_datum_shift_Pa"]) < 1e-8)}


if __name__ == "__main__":
    result = audit(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
