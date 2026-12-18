"""Audit R34 raw MOM6 restarts, native phases, masks and component inventories."""
import sys
from pathlib import Path

import numpy as np
from scipy.io import netcdf_file

from native_cases import ARMS, EXPECTED_KG, read, sha, write, nc
from mom6_contract_b import column, geometry, stocks

FIELDS = ("h_predia", "salt_predia", "h_preale", "S_preale", "lprec", "salt_flux",
          "volcello", "masscello", "salt")


def audit_arm(case, initial, expected, tolerance):
    assert read(case/"RUN_EXIT.json")["exit_code"] == 0, "native exit"
    g, source = geometry(case)
    wet = g["wet"] == 1
    row = source[source[:, 2] == 1][0]
    applied = row[3]*row[4]*row[5:7]
    assert np.max(abs(applied-expected)) < 1e-12 and np.all(source[source[:, 2] == 0, 5:7] == 0)
    assert sha(case/"R33_IC.nc") == initial
    start = nc(case/"R33_IC.nc", ("h", "Salt"))
    restart = case/"RESTART/MOM.res.nc"
    final = nc(restart, ("h", "Salt", "u", "v", "Time"))
    stats = nc(case/"ocean.stats.nc", ("Time", "Mass", "Salt", "Mass_lay", "Ntrunc"))
    assert np.array_equal(stats["Time"], [0., 60.]) and not np.any(stats["Ntrunc"])
    assert abs(final["Time"].item()*86400 - 60.) < 1e-12
    start_h, start_s = stocks(start, row[3])
    final_h, final_s = stocks(final, row[3])
    solution = float(final_h.sum()-start_h.sum())
    salt = float(final_s.sum()-start_s.sum())
    change = np.array([solution-salt, salt])
    budgets = {
        "component_residual_kg": (change-applied).tolist(),
        "native_stats_residual_kg": [float(final_h.sum()-stats["Mass"][-1]),
                                     float(final_s.sum()-stats["Salt"][-1])],
        "total_residual_kg": float(solution-sum(applied)),
    }
    diag = case/"contract_b.nc"
    terms = {}
    observed_faces = {}
    with netcdf_file(diag, mmap=False) as ds:
        assert np.array_equal(ds.variables["time"].data, [60.])
        for name in FIELDS:
            variable = ds.variables[name]
            values = variable.data[-1]
            missing = values == variable._attributes["_FillValue"]
            assert np.array_equal(missing, np.broadcast_to(~wet, values.shape)), name
            assert np.all(np.isfinite(values[~missing])), name
            terms[name] = values[..., 2, 2].copy()
        for name, velocity, metric in (("uh", "u", "dyCuo"), ("vh", "v", "dxCvo")):
            variable = ds.variables[name]
            values = variable.data[-1]
            missing = values == variable._attributes["_FillValue"]
            # In this geometry every transport face is closed by the native
            # metric. FMS can mask those diagnostics entirely.
            assert not np.any(g[metric]) and not np.any(final[velocity])
            assert not np.any(values[~missing]), name
            observed_faces[name] = {"masked": int(missing.sum()), "observed": int((~missing).sum()),
                                   "native_restart_velocity_max_m_s": 0.}
    assert abs(terms["lprec"]-row[5]) < 1e-12 and abs(terms["salt_flux"]-row[6]) < 1e-12
    predia_h = terms["h_predia"]*row[3]
    predia_s = predia_h*terms["salt_predia"]/1000
    preale_h = terms["h_preale"]*row[3]
    preale_s = preale_h*terms["S_preale"]/1000
    assert np.all(predia_h > 0) and np.all(preale_h > 0) and np.all(terms["volcello"] > 0)
    budgets["ALE_residual_kg"] = [float(final_h.sum()-preale_h.sum()), float(final_s.sum()-preale_s.sum())]
    budgets["pre_diabatic_residual_kg"] = [float(predia_h.sum()-start_h.sum()), float(predia_s.sum()-start_s.sum())]
    budgets["diagnostic_restart_residual_kg"] = [
        float((terms["masscello"]*row[3]).sum()-final_h.sum()),
        float((terms["masscello"]*row[3]*terms["salt"]/1000).sum()-final_s.sum()),
    ]
    error = max(float(np.max(abs(np.asarray(v)))) for v in budgets.values())
    return {"verdict": "PASS_CONTRACT_B_NATIVE_COMPONENTS" if error <= tolerance else "FAIL_CONSERVATION",
            "expected_kg": list(expected), "applied_solvent_salt_kg": applied.tolist(),
            "observed_solvent_salt_kg": change.tolist(), "original_abs_mass_tolerance_kg": tolerance,
            "maximum_budget_error_kg": error, "clock_s": stats["Time"].tolist(), "budgets": budgets,
            "initial_mass_and_salt_kg": [start_h.tolist(), start_s.tolist()],
            "pre_diabatic_mass_and_salt_kg": [predia_h.tolist(), predia_s.tolist()],
            "pre_ALE_mass_and_salt_kg": [preale_h.tolist(), preale_s.tolist()],
            "final_mass_and_salt_kg": [final_h.tolist(), final_s.tolist()],
            "final_volume_m3": terms["volcello"].tolist(), "native_face_scope": observed_faces,
            "restart_sha256": sha(restart), "native_diag_sha256": sha(diag)}


def audit(work):
    criteria = read(work/"native_contract.json")["mom6"]
    arms = {}
    for arm in ARMS:
        try:
            arms[arm] = audit_arm(work/f"native_mom6_b_{arm}", criteria["initial_state_sha256"],
                                  EXPECTED_KG[arm], criteria["abs_mass_tolerance_kg"])
        except (AssertionError, KeyError, ValueError, OSError) as exc:
            import traceback
            arms[arm] = {"verdict": "FAIL_OBSERVATION", "detail": str(exc),
                         "failed_check": traceback.extract_tb(exc.__traceback__)[-1].line}
    return {"Contract_B_status": "PASS" if all(x["verdict"].startswith("PASS") for x in arms.values()) else "FAIL",
            "scope": "manufactured closed 25 m² column only", "attempts": len(arms), "arms": arms,
            "decoder": "Use native NetCDF _FillValue for dry faces, and require native zero face metrics and velocities."}


if __name__ == "__main__":
    work = Path(sys.argv[1])
    write(Path(sys.argv[2]), audit(work))
