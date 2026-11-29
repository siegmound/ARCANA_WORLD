"""Postflight the three saved PETSc states without rerunning MINRES."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy import sparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r12"))
from accuracy import components, petsc
from gravity import digest, sealed
from mpi_check import physical

PIN = json.loads((HERE / "contract.json").read_text())
CASES = ("exact", "pressure", "rational")
AUDIT = ("native_residual_without_gauge_multipliers", "force", "moment", "work",
         "net_force", "DG", "volume", "inner_area", "outer_area")


def read_state(path, size):
    with path.open("rb") as f:
        if np.fromfile(f, ">i4", 2).tolist() != [1211214, size]:
            raise ValueError("PETSC_STATE_HEADER")
        state = np.fromfile(f, ">f8", size).astype(float)
        if len(state) != size or f.read(1) or not np.isfinite(state).all():
            raise ValueError("PETSC_STATE_PAYLOAD")
    return state


def compare(x, ref, indices, metric=None):
    d = x[indices] - ref[indices]
    q = ref[indices]
    if metric is None:
        absolute, scale = np.linalg.norm(d), np.linalg.norm(q)
    else:
        absolute, scale = np.sqrt(d @ (metric @ d)), np.sqrt(q @ (metric @ q))
    return dict(absolute=float(absolute), scaled=float(absolute / max(scale, 1.)))


def run(out, saved, r11, r12, oracle, finalize):
    def member(root, name, version):
        return sealed(root, name, PIN[f"R{version}_manifest"])

    frozen = member(r12, "mpi/state_4_1.petsc", 12)
    source = saved / "frozen.petsc"
    if digest(frozen) != digest(source):
        raise ValueError("FROZEN_OPERATOR_DRIFT")
    A, rhs = petsc(source)
    layout = json.loads(member(r11, "s5_496/layout.json", 11).read_text())
    nv = layout["nv"]
    ng = A.shape[0] - 4
    nt = layout["nl"]
    np_end = ng - nt
    if np_end - nv != layout["npres"]:
        raise ValueError("FROZEN_LAYOUT")
    pressure, reaction = slice(nv, np_end), slice(np_end, ng)
    Q = sparse.load_npz(member(r11, "s5_496/pressure_mass.npz", 11))
    M = sparse.load_npz(member(r11, "s5_496/trace_L2_mass.npz", 11))
    if Q.shape != (np_end-nv,)*2 or M.shape != (nt,)*2:
        raise ValueError("BLOCK_LAYOUT")
    oracle_pin = "3875a7ed6d69e8af3df8f58263ced432faad703c7c81eea74031aa5c54f5aea3"
    ref_path = sealed(oracle.parent, f"{oracle.name}/4_state.npy", oracle_pin)
    ref = np.load(ref_path)
    dg = json.loads(sealed(oracle.parent, f"{oracle.name}/4.json", oracle_pin).read_text())["DG_residual"]
    refined = np.load(member(r12, "G49_G49_refined.npy", 12)).astype(float)
    states = [read_state(saved / f"{case}.state", A.shape[0]) for case in CASES]
    kernel = np.linalg.norm(A[:nv, nv-3:nv].data)/np.linalg.norm(A.data)
    tol = PIN["local_assembly"]["historical_tolerance_unchanged"]
    rows = {}
    if not finalize:
        out.mkdir()
    field = physical(4, ref, states)
    same_field = physical(4, refined, states)
    for name, state, field_delta, same_delta in zip(CASES, states, field, same_field, strict=True):
        residual = A @ state - rhs
        native = out / f"{name}.txt"
        if not finalize:
            with native.open("x") as f:
                np.savetxt(f, np.column_stack((np.zeros_like(rhs), rhs, state, residual)), fmt="%.17g")
        stats = json.loads((saved / f"{name}.json").read_text())
        coeff = components(state, ref, nv)
        row = dict(coefficients_S5=coeff, coefficients_refined_R12_G49=components(state, refined, nv),
                   pressure_L2_S5=compare(state, ref, pressure, Q),
                   reaction_L2_S5=compare(state, ref, reaction, M),
                   gauge_multiplier_delta_S5=compare(state, ref, slice(ng, None)),
                   physical_velocity_L2_relative_S5=field_delta, physical_velocity_L2_relative_R12_G49=same_delta,
                   relative_residual=float(np.linalg.norm(residual)/np.linalg.norm(rhs)), primal_rotation_kernel=float(kernel),
                   gauge_constraints=float(np.linalg.norm(residual[ng:])/max(np.linalg.norm(rhs), 1.)),
                   historical_coefficient_pass=coeff["original_velocity"] <= tol,
                   saved_solver_report=stats)
        if finalize:
            native_stats = dict(zip(AUDIT, map(float, np.loadtxt(native.with_suffix(".txt.audit"))), strict=True))
            row["native_mechanical_audit"] = native_stats
            row["DG_difference_from_S5"] = abs(native_stats["DG"] - dg)
            check = [row["relative_residual"], kernel, row["gauge_constraints"], row["DG_difference_from_S5"],
                     *(native_stats[q] for q in AUDIT[:5])]
            row["mechanical_pass"] = bool(max(check) <= tol)
        rows[name] = row
    if finalize:
        result = dict(operator_sha256=digest(source), original_oracle_sha256=digest(oracle / "4_state.npy"),
                      threshold=tol, cases=rows, all_historical_coefficient_pass=all(x["historical_coefficient_pass"] for x in rows.values()))
        with (out / "postflight.json").open("x") as f:
            json.dump(result, f, indent=2, allow_nan=False)
            f.write("\n")


if __name__ == "__main__":
    run(*(Path(x) for x in sys.argv[1:6]), finalize=sys.argv[6] == "finalize")
