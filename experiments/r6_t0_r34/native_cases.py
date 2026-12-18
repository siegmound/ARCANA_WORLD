"""Freeze and launch the exact R34 native ASPECT and MOM6 manufactured cases."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent/"r6_t0_r33"))
from aspect_native_trace import R31_BUILD, SOURCE_CASE, isolated, ENV
from mom6_contract_b import ARMS, EXPECTED_KG, FIELDS, nc
from mom6_initial import BUILD, COMMAND, LIBS, REPO, iso, read, sha, write
sys.path.insert(0, str(CODE.parent/"r6_thermo_provider_pilot_v1"))
from arcana_g47_archive import verify as exact_inventory

R33 = REPO.parent/"ARCANA_R6_T0_R33_DELIVERY_NEW01"
R33_ROOT = "R6_T0_P1R33_20261218_NEW01"
R33_FAIR = R33/"fair-fresh-restore"/R33_ROOT
R33_PUBLIC = R33/"github-remote-restore"/R33_ROOT
R33_RECEIPT = CODE.parent/"r6_t0_r33/receipt.json"
R33_TOP = "4e71874384598a848e8e4d0e4a08f6ad70e7db58"
ASPECT_PLUGIN = R33_FAIR/"build_aspect_trace/build/libhollow_sphere.release.so"
ASPECT_IDENTITY = R33_FAIR/"build_aspect_trace/identity.json"
MOM_CASE = R33_FAIR/"native_mom6_zero_r33_ale"


def verify_baseline():
    receipt = read(R33_RECEIPT)
    refs = {branch: sha_ for sha_, branch in (line.split() for line in (R33/"verified-final-remote-refs.txt").read_text().splitlines())}
    assert refs["refs/heads/r6/g36r2-fair-repair-20261127"] == R33_TOP
    assert refs["refs/heads/evidence/r6-t0-p1r33-20261218-new01"] == receipt["evidence_commit"] == "9fd8e48ab8a54ee63cbaa3c7d5d9b99034c98bd2"
    assert receipt["scientific_commit"] == "4a50fd87689fe5a4d4bc9be97b5f73159bfaa6c4" and receipt["remote_publication"] == "PASS"
    assert receipt["CANON_R_G_SCOPE"] == "PASS" and receipt["T0_R_D"] == "CLOSED_1_OF_8"
    assert receipt["replay"]["histories"] == 44 and receipt["scoped_regressions"]["after_FAIR_restore"] == 156
    for scope, root in (("fair",R33_FAIR), ("github",R33_PUBLIC)):
        expected = receipt["archives"][scope]
        actual = exact_inventory(root)
        assert actual["files"] == expected["files"] and actual["manifest_sha256"] == expected["manifest_sha256"]
        assert sha(R33/f"r33-{scope}.tar.zst") == expected["archive_sha256"]
    return {"R33_closure": R33_TOP, "R33_science": receipt["scientific_commit"], "R33_evidence": receipt["evidence_commit"],
            "archives": receipt["archives"], "histories": 44, "prior_fixture_reports": 7}


def aspect_inputs():
    prior = read(SOURCE_CASE/"CASE_SPEC.json")
    core = read(R31_BUILD.parent/"identity.json")
    assert sha(R31_BUILD/core["core_relative"]) == prior["corrected_binary"] == core["core_after_sha256"]
    assert sha(ASPECT_PLUGIN) == read(ASPECT_IDENTITY)["driver_sha256"] == read(R33_FAIR/"aspect.json")["native"]["isolated_boundary_plugin"]["driver_sha256"]
    source = SOURCE_CASE/"input.prm"
    assert sha(source) == prior["parameter_sha256"]
    plugins = {}
    for name, old_sha in prior["plugins"].items():
        extension = name.replace(".so", ".release.so")
        old = SOURCE_CASE/extension
        assert sha(old) == old_sha
        plugins[extension] = ASPECT_PLUGIN if name == "libhollow_sphere.so" else old
    return core, source, plugins


def mom_inputs(arm):
    parent = read(MOM_CASE/"PREFLIGHT.json")
    initial = read(R33_FAIR/"mom6_initial.json")
    assert sha(MOM_CASE/"R33_IC.nc") == initial["state_sha256"]
    for name in ("MOM_input","input.nml","topog.nc"):
        assert sha(MOM_CASE/name) == parent["input_files"][name]
    text = (MOM_CASE/"MOM_input").read_text()
    assert all(v in text for v in ("DAYMAX = 60.0", "USE_REGRIDDING = True", "BOUSSINESQ = False", 'BUOY_CONFIG = "USER"'))
    assert "ENERGYSAVEDAYS" not in text and "RESTART_CONTROL = -1" in text
    # Request a diagnostic at the sole accepted step and keep model inputs
    # and the producer unchanged.
    text = text.replace("RESTART_CONTROL = -1","RESTART_CONTROL = 1") + "ENERGYSAVEDAYS = 60.0\n"
    fields = (MOM_CASE/"available_diags.000000").read_text()
    assert all(f'"{name}"' in fields for name in FIELDS)
    lines = ['"ARCANA R34 Contract B"', '1 1 1 0 0 0', '"contract_b",60,"seconds",1,"seconds","time"']
    lines.extend(f'"ocean_model","{name}","{name}","contract_b","all",.false.,"none",1' for name in FIELDS)
    ini = nc(MOM_CASE/"R33_IC.nc", ("Time",))
    assert ini["Time"].item() == 0.
    return {"MOM_input": text.encode(),
            "input.nml": (MOM_CASE/"input.nml").read_bytes(),
            "topog.nc": (MOM_CASE/"topog.nc").read_bytes(),
            "diag_table": ("\n".join(lines)+"\n").encode(),
            "source_request.txt": (" ".join(f"{r:.17g}" for r in ARMS[arm])+"\n").encode()}


def freeze(work):
    from hashlib import sha256
    baseline = verify_baseline()
    write(work/"baseline.json", baseline)
    core, inp, plugins = aspect_inputs()
    case_hash = {str(n): sha256((inp.read_text() if n==1 else inp.read_text().replace(", ./libarcana_r23_native.so","")).encode()).hexdigest()
                 for n in (1,2,4,8)}
    r31 = read(CODE.parent/"r6_t0_r31/contract.json")
    initial = read(R33_FAIR/"mom6_initial.json")
    exe = BUILD/"mom-build/MOM6"
    pin = read(BUILD/"identity.json")
    assert sha(exe) == pin["MOM6_binary_sha256"]
    manifest = {"authority": {"ASPECT": "R34-D one serial on R31 geometry; 2/4/8 only after complete serial PASS.",
                              "MOM6": "R34-E one attempt each of the zero, pure, saline arms."},
                "R33": baseline, "handoff_sha256": sha(work/"handoff.md"),
                "aspect": {"runtime_sha256": core["core_after_sha256"], "plugins": {k:sha(v) for k,v in plugins.items()},
                           "input_sha256_by_ranks": case_hash,"gates":r31["gates"] | {"native_trace_abs_m_s":1e-10},
                           "budget":r31["budget"]["adaptive"],"R33_trace_sha256":sha(R33_FAIR/"aspect_corrected_trace.npz")},
                "mom6": {"runtime":pin, "initial_state_sha256":initial["state_sha256"], "clock_s":[0,60],
                         "case_input_sha256":{arm:{k:sha256(v).hexdigest() for k,v in mom_inputs(arm).items()} for arm in ARMS},
                         "expected_posts_kg":EXPECTED_KG,"abs_mass_tolerance_kg":initial["frozen_native_mass_budget_abs_kg"],
                         "source_abs_rate_tolerance":1e-12,"budget":r31["budget"]["MOM6"]},
                "global_scope":"No regional physical or canonical execution implied"}
    write(work/"native_contract.json",manifest)


def aspect(case, ranks):
    manifest = read(case.parent/"native_contract.json")["aspect"]
    if ranks != 1:
        assert read(case.parent/"aspect_serial.json")["verdict"] == "PASS_SERIAL_ADAPTIVE"
    core, source, plugins = aspect_inputs()
    assert manifest["runtime_sha256"] == core["core_after_sha256"]
    in_container = "/home/dealii/aspect/"+core["core_relative"]
    for name,path in plugins.items():
        assert sha(path) == manifest["plugins"][name]
        shutil.copyfile(path,case/name)
    text = source.read_text()
    if ranks!=1:
        text = text.replace(", ./libarcana_r23_native.so","")
    params = case/"input.prm"
    params.write_text(text)
    assert sha(params) == manifest["input_sha256_by_ranks"][str(ranks)]
    legacy = read(SOURCE_CASE/"CASE_SPEC.json")
    write(case/"CASE_SPEC.json", legacy | {"ranks":ranks,"name":f"R34_trace_{ranks}",
         "parameter_sha256":sha(params),"trace_plugin": read(ASPECT_IDENTITY),
         "contract_sha256":sha(case.parent/"native_contract.json")})
    args = isolated(case,R31_BUILD,['ldd "$1" > loader.txt && ! grep -q "not found" loader.txt && '
        'exec mpirun --bind-to none --mca pml ob1 --mca btl self,vader --mca btl_vader_single_copy_mechanism none '
        '-np "$2" "$1" input.prm', "trace", in_container, str(ranks)])
    os.execve(args[0],args,ENV|{"ARCANA_G46_MATRIX":"1"})


def mom6(case, arm):
    manifest = read(case.parent/"native_contract.json")["mom6"]
    assert sha(BUILD/"mom-build/MOM6") == manifest["runtime"]["MOM6_binary_sha256"]
    for name,payload in mom_inputs(arm).items():
        path = case/name
        path.write_bytes(payload)
        assert sha(path) == manifest["case_input_sha256"][arm][name]
    (case/"INPUT").mkdir()
    (case/"RESTART").mkdir()
    ldd = iso(case,f"{LIBS} ldd {COMMAND}",((BUILD,"/build"),))
    assert "not found" not in ldd
    (case/"loader.txt").write_text(ldd)
    write(case/"PREFLIGHT.json", {"arm":arm,"inputs":manifest["case_input_sha256"][arm],
                                 "binary_sha256":manifest["runtime"]["MOM6_binary_sha256"],
                                 "contract_sha256":sha(case.parent/"native_contract.json")})
    try:
        print(iso(case,f"{LIBS} exec {COMMAND}",((BUILD,"/build"),)),end="")
    except subprocess.CalledProcessError as error:
        print(error.stdout,end="")
        raise SystemExit(error.returncode) from None


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "freeze":
        freeze(Path(sys.argv[2]))
    elif action == "aspect":
        aspect(Path.cwd(),int(sys.argv[2]))
    else:
        mom6(Path.cwd(),sys.argv[2])
