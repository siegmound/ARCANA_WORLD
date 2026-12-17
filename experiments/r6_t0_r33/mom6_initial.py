"""Use the pinned MOM6 initialization writer before the first evolution call."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent / "r6_t0_r32"))
from mom6_preflight import BUILD, COMMAND, LIBS, R31_FAIR, REPO, iso, read, sha, write

R32 = REPO.parent / "ARCANA_R6_T0_R32_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R32_20261218_NEW01"
CASE32 = R32 / "native_mom6_geometry_r32_5x5"
DRIVER = "config_src/drivers/solo_driver/MOM_driver.F90"
MARKER = "R33_INITIAL_STATE_WRITTEN_BEFORE_FIRST_STEP"


def build(case):
    pin = read(BUILD / "identity.json")
    assert sha(BUILD / "mom-build/MOM6") == sha(R31_FAIR / "build_mom6/mom-build/MOM6") == pin["MOM6_binary_sha256"]
    source_dir = f"MOM6-{pin['MOM6_commit']}"
    old = BUILD / source_dir / DRIVER
    assert sha(old) == read(CASE32 / "PREFLIGHT.json")["driver_sha256"]
    raw = old.read_text()
    step = "call step_MOM("
    target = "      call finish_MOM_initialization(Time, dirs, MOM_CSp)"
    assert raw.count(target) == 1 and raw.index("call set_forcing(") < raw.index(target) < raw.index(step)
    edited = raw.replace(target, target + f"""
      call MOM_mesg("{MARKER}", 0)
      call cpu_clock_end(mainClock)
      call io_infra_end()
      call MOM_infra_end()
      stop""")
    # Keep the original core, read-only dependency mounts and original ABI.
    shutil.copytree(BUILD / source_dir, case / source_dir, symlinks=True)
    shutil.copytree(BUILD / "mom-build", case / "mom-build", symlinks=True)
    shutil.copytree(BUILD / "mom-link", case / "mom-link", symlinks=True)
    driver = case / source_dir / DRIVER
    driver.write_text(edited)
    deps = BUILD.parent / "build_mom6_dependencies_bound"
    old_objects = {p.name: sha(p) for p in (BUILD / "mom-build").glob("*.o") if p.name != "MOM_driver.o"}
    print(iso(case, f"{LIBS} cd mom-build && make -j2 MOM6", ((deps, "/dependencies"),)), end="")
    assert old_objects == {p.name: sha(p) for p in (case / "mom-build").glob("*.o") if p.name != "MOM_driver.o"}
    binary = case / "mom-build/MOM6"
    assert sha(binary) != pin["MOM6_binary_sha256"]
    write(case / "identity.json", {"MOM6_parent": pin, "binary_sha256": sha(binary),
                                   "driver_before": sha(old), "driver_after": sha(driver),
                                   "unchanged_object_count": len(old_objects),
                                   "mechanism": "Minimum pre-step stop after native finish_MOM_initialization and zero USER setup."})


def smoke(case):
    harness = case.parent / "build_mom6_initial_writer"
    identity = read(harness / "identity.json")
    binary = harness / "mom-build/MOM6"
    assert binary.stat().st_mode & 0o111 and sha(binary) == identity["binary_sha256"]
    for name in ("input.nml", "diag_table", "topog.nc", "source_request.txt"):
        source = CASE32 / name
        assert sha(source) == read(CASE32 / "PREFLIGHT.json")["inputs"][name]
        shutil.copyfile(source, case / name)
    for name in ("INPUT", "RESTART"):
        (case / name).mkdir()
    raw = (CASE32 / "MOM_input").read_text()
    raw = raw.replace("DAYMAX = 0.0", "DAYMAX = 60.0").replace('"R32_IC"', '"R33_IC"')
    # One nominal bottom layer. The tested initialization uses no bottom drag,
    # no extra near-bottom viscosity, and constant-temperature/salinity inputs.
    extra = {"HBBL": "5.0", "BOTTOMDRAGLAW": "False", "KV_EXTRA_BBL": "0.0",
             "HMIX_FIXED": "1.0", "KV": "1.0e-6", "KD": "0.0", "RESTOREBUOY": "False",
             "USE_REGRIDDING": "True", "BULKMIXEDLAYER": "False"}
    raw += "".join(f"{key} = {value}\n" for key, value in extra.items())
    (case / "MOM_input").write_text(raw)
    names = re.findall(r"^([A-Z_\d]+)\s*=", raw, re.MULTILINE)
    assert len(set(names)) == len(names)
    assert "SAVE_INITIAL_CONDS = True" in raw and "RESTART_CONTROL = -1" in raw
    assert "NIGLOBAL = 5" in raw and "NJGLOBAL = 5" in raw and "NIHALO = 4" in raw and "NJHALO = 4" in raw
    ldd = iso(case, f"{LIBS} ldd {COMMAND}", ((harness, "/build"),))
    assert "not found" not in ldd
    (case / "loader.txt").write_text(ldd)
    write(case / "PREFLIGHT.json", {"parameters": extra, "all_input_keys": names, "binary_sha256": sha(binary),
                                   "nominal_daymax_only_enables_writer_entry_s": 60,
                                   "native_advance_calls_allowed": 0, "input_files": {
                                       path.name: sha(path) for path in case.iterdir() if path.is_file()
                                   }})
    try:
        print(iso(case, f"{LIBS} exec {COMMAND}", ((harness, "/build"),)), end="")
    except subprocess.CalledProcessError as error:
        print(error.stdout, end="")
        raise SystemExit(error.returncode) from None


if __name__ == "__main__":
    {"build": build, "smoke": smoke}[sys.argv[1]](Path.cwd())
