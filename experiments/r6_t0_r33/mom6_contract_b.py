"""Audit MOM6 zero-time state and stage three independently observed mass arms."""
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys

import numpy as np
from scipy.io import netcdf_file

from mom6_initial import BUILD, CODE, COMMAND, LIBS, MARKER, iso, read, sha, write

ARMS = {"zero": (0.0, 0.0), "pure": (0.05, 0.0), "saline": (0.04825, 0.00175)}
EXPECTED_KG = {"zero": (0., 0.), "pure": (75., 0.), "saline": (72.375, 2.625)}
FIELDS = ("h_predia", "salt_predia", "h_preale", "S_preale", "uh", "vh",
          "lprec", "salt_flux", "volcello", "masscello", "salt")


def nc(path, fields):
    with netcdf_file(path, mmap=False) as ds:
        return {key: ds.variables[key][:].copy() for key in fields}


def column(values):
    return values[..., 2, 2]


def geometry(case):
    g = nc(case/"ocean_geometry.nc", ("Ah", "D", "wet", "dxCvo", "dyCuo"))
    owner = g["wet"] == 1
    assert owner.shape == (5, 5) and owner.sum() == 1 and owner[2, 2]
    assert g["Ah"][owner].item() == 25. and g["D"][owner].item() == 15.
    assert not np.any(g["dxCvo"]) and not np.any(g["dyCuo"])
    d = np.loadtxt(case/"r31_user_source.txt")
    assert d.shape == (25, 9) and np.count_nonzero(d[:, 2]) == 1
    assert np.all(d[:, 3:5] == [25., 60.]) and not np.any(d[:, 7:9])
    return g, d


def stocks(record, area):
    layer = column(record["h"])[-1]*area
    ref_salt = column(record["Salt"])[-1]/1000
    dissolved = layer*ref_salt
    return layer, dissolved


def verify_initial(work):
    case = work/"native_mom6_zero_r33_ale"
    assert read(case/"RUN_EXIT.json")["exit_code"] == 0
    output = (case/"STDOUT.txt").read_text()
    assert MARKER in output and "Total Mass:" in output
    assert not (case/"exitcode").exists() and not list((case/"RESTART").glob("*.nc"))
    g, native_source = geometry(case)
    root = case/"R33_IC.nc"
    initial = nc(root, ("h", "Temp", "Salt", "u", "v", "eta", "Time"))
    assert np.array_equal(initial["Time"], [0.]) and not np.any(initial["u"]) and not np.any(initial["v"])
    assert np.all(column(initial["Temp"]) == 10.) and np.all(column(initial["Salt"]) == 35.)
    assert all(initial[k].dtype.itemsize == 8 for k in ("h", "Salt", "eta"))
    assert not np.any(native_source[:, 5:7])
    h = -np.diff(column(initial["eta"])[-1])
    assert np.all(h > 0) and abs(h.sum()-15.) < 2e-12
    area = g["Ah"][2, 2]
    mass, salt = stocks(initial, area)
    stats = nc(case/"ocean.stats.nc", ("Time", "Mass", "Salt"))
    assert np.array_equal(stats["Time"], [0.])
    # Roundoff allowance for subtracting nearly equal states and assembling
    # the small regridding inventory. This uses binary64 arithmetic and the
    # observed mass scale, independently from the applied source targets.
    tolerance = float(1024*np.finfo(np.float64).eps*stats["Mass"][0])
    independent = [float(mass.sum()-stats["Mass"][0]), float(salt.sum()-stats["Salt"][0])]
    assert max(map(abs, independent)) <= tolerance
    diags = (case/"available_diags.000000").read_text()
    assert all(f'"{field}"' in diags for field in FIELDS)
    parent = read(BUILD/"identity.json")
    source = BUILD/f"MOM6-{parent['MOM6_commit']}"
    forcing = source/"src/core/MOM_forcing_type.F90"
    raw = forcing.read_text()
    assert "netMassInOut(i) = netMassInOut(i) + dt * (scale * fluxes%salt_flux(i,j))" in raw
    assert "1000.0*US%ppt_to_S * fluxes%salt_flux(i,j)" in raw
    cfg = (case/"MOM_input").read_text()
    assert all(s in cfg for s in ("USE_REGRIDDING = True", "BOUSSINESQ = False", 'EQN_OF_STATE = "TEOS10"',
                                   'BUOY_CONFIG = "USER"', "BULKMIXEDLAYER = False"))
    return {"verdict": "PASS_R33_NATIVE_ZERO_EVOLUTION_INITIAL_STATE",
            "source_observation_sha256": sha(case/"r31_user_source.txt"), "state_sha256": sha(root),
            "native_driver_sha256": read(work/"build_mom6_initial_writer/identity.json")["binary_sha256"],
            "core_source_forcing_sha256": sha(forcing), "time_s": 0.0, "native_steps": 0,
            "native_wet_area_m2": float(area), "wet_layers_m": h.tolist(), "wet_layer_volume_m3": (area*h).tolist(),
            "total_solution_kg": float(mass.sum()), "reference_salt_kg": float(salt.sum()),
            "solvent_kg": float((mass-salt).sum()), "independent_mass_and_salt_delta_kg": independent,
            "frozen_native_mass_budget_abs_kg": tolerance, "native_diag_registry_fields": list(FIELDS)}


def stage(case, arm):
    work = case.parent
    initial = read(work/"mom6_initial.json")
    assert initial["verdict"] == "PASS_R33_NATIVE_ZERO_EVOLUTION_INITIAL_STATE"
    authority = read(work/"MOM6_CONTRACT_B_AUTHORITY.json")
    assert arm in authority["cases"] and authority["attempt_limit_each"] == 1
    parent = work/"native_mom6_zero_r33_ale"
    for name in ("input.nml", "topog.nc"):
        shutil.copyfile(parent/name, case/name)
    for name in ("INPUT", "RESTART"):
        (case/name).mkdir()
    # Keep the qualified zero-time state and use the original R31 executable.
    # Only the output filenames, final restart policy and forcing requests vary.
    raw = (parent/"MOM_input").read_text().replace("RESTART_CONTROL = -1", "RESTART_CONTROL = 1")
    (case/"MOM_input").write_text(raw)
    (case/"source_request.txt").write_text(" ".join(f"{r:.17g}" for r in ARMS[arm])+"\n")
    lines = ['"ARCANA R33 Contract B"', '1 1 1 0 0 0', '"contract_b",60,"seconds",1,"seconds","time"']
    lines.extend(f'"ocean_model","{name}","{name}","contract_b","all",.false.,"none",1' for name in FIELDS)
    (case/"diag_table").write_text("\n".join(lines)+"\n")
    binary = BUILD/"mom-build/MOM6"
    pin = read(BUILD/"identity.json")
    assert sha(binary) == pin["MOM6_binary_sha256"] and binary.stat().st_mode & 0o111
    ldd = iso(case, f"{LIBS} ldd {COMMAND}", ((BUILD, "/build"),))
    assert "not found" not in ldd
    (case/"loader.txt").write_text(ldd)
    write(case/"PREFLIGHT.json", {"initial_identity": initial["state_sha256"],
          "arm": arm, "binary_sha256": sha(binary), "mass_tolerance_kg": initial["frozen_native_mass_budget_abs_kg"],
          "expected_component_kg": EXPECTED_KG[arm], "timing_s": [0, 60],
          "input_files": {name: sha(case/name) for name in ("MOM_input", "input.nml", "topog.nc", "diag_table", "source_request.txt")}})
    try:
        print(iso(case, f"{LIBS} exec {COMMAND}", ((BUILD, "/build"),)), end="")
    except subprocess.CalledProcessError as error:
        print(error.stdout, end="")
        raise SystemExit(error.returncode) from None

def validate_arm(work, arm):
    case = work/f"native_mom6_b_{arm}"
    initial = read(work/"mom6_initial.json")
    tol = initial["frozen_native_mass_budget_abs_kg"]
    exit_report = read(case/"RUN_EXIT.json")
    if exit_report["exit_code"] != 0:
        messages = [p for p in (case/"warnfile.000000.out", case/"STDOUT.txt") if p.is_file()]
        return {"verdict": "FAIL_NATIVE_EXIT", "exit": exit_report["exit_code"], "logs": {p.name: sha(p) for p in messages}}
    try:
        g, source = geometry(case)
        row = source[source[:, 2] == 1][0]
        applied = row[3]*row[4]*row[5:7]
        expected = np.asarray(EXPECTED_KG[arm])
        assert np.max(abs(applied-expected)) < 1e-12
        assert np.all(source[source[:, 2] == 0, 5:7] == 0.)
        case_initial = nc(case/"R33_IC.nc", ("h", "Salt", "Temp", "eta", "Time"))
        original = nc(work/"native_mom6_zero_r33_ale/R33_IC.nc", ("h", "Salt", "Temp", "eta", "Time"))
        assert all(np.array_equal(case_initial[k], original[k]) for k in original)
        stats = nc(case/"ocean.stats.nc", ("Time", "Mass", "Salt", "Mass_lay"))
        assert np.array_equal(stats["Time"], [0., 60.])
        restart_file, = (case/"RESTART").glob("MOM.res.nc")
        final = nc(restart_file, ("h", "Salt"))
        start_h, start_s = stocks(case_initial, row[3])
        end_h, end_s = stocks(final, row[3])
        solution_change = float(end_h.sum()-start_h.sum())
        salt_change = float(end_s.sum()-start_s.sum())
        solvent_change = solution_change-salt_change
        closure = np.array([solvent_change, salt_change])-applied
        assert np.max(abs(closure)) <= tol
        assert abs(end_h.sum()-stats["Mass"][-1]) <= tol and abs(end_s.sum()-stats["Salt"][-1]) <= tol
        assert abs(solution_change-sum(applied)) <= tol
        diagnostic = case/"contract_b.nc"
        terms = nc(diagnostic, FIELDS+("time",))
        assert not np.any(np.where(abs(terms["uh"]) < 1e30, terms["uh"], 0.))
        assert not np.any(np.where(abs(terms["vh"]) < 1e30, terms["vh"], 0.))
        assert abs(column(terms["lprec"])[-1]-row[5]) < 1e-12
        assert abs(column(terms["salt_flux"])[-1]-row[6]) < 1e-12
        def phase(hname, sname):
            layer = column(terms[hname])[-1]*row[3]
            salt = layer*column(terms[sname])[-1]/1000
            assert np.all(np.isfinite(layer)) and np.all(layer > 0) and np.all(np.isfinite(salt))
            return layer, salt
        predia_h, predia_s = phase("h_predia", "salt_predia")
        preale_h, preale_s = phase("h_preale", "S_preale")
        # A phase observation can be offset by the native ordering; record
        # its amounts explicitly and require conservation across the ALE map.
        assert abs(preale_h.sum()-end_h.sum()) <= tol and abs(preale_s.sum()-end_s.sum()) <= tol
        return {"verdict": "PASS_CONTRACT_B_NATIVE_COMPONENTS", "clock_s": stats["Time"].tolist(),
                "expected_kg": expected.tolist(), "applied_solvent_salt_kg": applied.tolist(),
                "measured_solvent_salt_kg": [solvent_change, salt_change],
                "total_solution_change_kg": solution_change, "max_B_error_kg": float(max(abs(closure))),
                "initial_layer_mass_kg": start_h.tolist(), "initial_salt_kg": start_s.tolist(),
                "pre_diabatic_mass_and_salt_kg": [predia_h.tolist(), predia_s.tolist()],
                "pre_ALE_mass_and_salt_kg": [preale_h.tolist(), preale_s.tolist()],
                "final_layer_mass_kg": end_h.tolist(), "final_salt_kg": end_s.tolist(),
                "native_diag_time": terms["time"].tolist(), "volume_m3": column(terms["volcello"])[-1].tolist(),
                "final_restart_sha256": sha(restart_file), "native_diag_sha256": sha(diagnostic)}
    except (AssertionError, KeyError, ValueError, OSError) as exc:
        # Keep the native run and expose the exact missing observables rather
        # than accepting an exit code as a conservation certificate.
        import traceback
        return {"verdict": "FAIL_INDEPENDENT_CONTRACT_B_ADJUDICATION", "detail": str(exc),
                "failed_check": traceback.extract_tb(exc.__traceback__)[-1].line,
                "available_files": sorted(p.name for p in case.iterdir() if p.is_file())}


def result(work):
    rows = {arm: validate_arm(work, arm) for arm in ARMS if (work/f"native_mom6_b_{arm}/RUN_EXIT.json").is_file()}
    return read(work/"mom6_initial.json") | {"Contract_B": rows,
        "Contract_B_status": "PASS" if len(rows) == 3 and all(a["verdict"] == "PASS_CONTRACT_B_NATIVE_COMPONENTS"
                                                               for a in rows.values()) else "BLOCKED_OR_FAILED",
        "scope": "Manufactured single wet column; no canonical ocean inventory admission."}


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "initial":
        work = Path(sys.argv[2])
        write(work/"mom6_initial.json", verify_initial(work))
    elif action == "audit":
        work = Path(sys.argv[2])
        write(work/"mom6.json", result(work))
    else:
        stage(Path.cwd(), action)
