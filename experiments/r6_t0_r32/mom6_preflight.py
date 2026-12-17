"""Stage the authorized zero-evolution MOM6 geometry smoke with the exact R31 binary."""
import os
from pathlib import Path
import re
import subprocess
import sys

import numpy as np
from scipy.io import netcdf_file

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent / "r6_t0_r31"))
from identity import REPO, read, sha, write
from mom6_driver import iso
from mom6_smoke import PARAMETERS

R31 = REPO.parent / "ARCANA_R6_T0_R31_DELIVERY_NEW01"
BUILD = R31 / "work/build_mom6"
R31_FAIR = R31 / "fair-fresh-restore/R6_T0_P1R31_20261212_NEW01"
LIBS = "export LD_LIBRARY_PATH=/runtime/ncf_install/lib:/runtime/nc_install/lib;"
COMMAND = "/build/mom-build/MOM6"

NML = """&MOM_input_nml
 output_directory = './'
 input_filename = 'n'
 parameter_filename = 'MOM_input'
 restart_input_dir = 'INPUT'
 restart_output_dir = 'RESTART'
/
&ocean_solo_nml
 date_init = 1,1,1,0,0,0
 calendar = 'NOLEAP'
/
&diag_manager_nml
/
&ocean_domains_nml
/
&fms2_io_nml
/
"""


def stage(case, width):
    authority = read(case.parent / "WP5_AUTHORITY.json")
    assert authority["per_named_case"] == 1
    identity = read(BUILD / "identity.json")
    actual = BUILD / "mom-build/MOM6"
    assert os.access(actual, os.X_OK)
    assert sha(actual) == sha(R31_FAIR / "build_mom6/mom-build/MOM6") == identity["MOM6_binary_sha256"]
    source = BUILD / f"MOM6-{identity['MOM6_commit']}"
    parser = source / "src/framework/MOM_get_input.F90"
    parser_digest = sha(parser)
    assert parser_digest == read(R31_FAIR / "mom6.json")["geometry_smoke"]["source_sha256"]
    assert 'parameter_filename(io)' in parser.read_text()
    restart = source / "src/framework/MOM_restart.F90"
    assert "filename(1:1) == 'n'" in restart.read_text()
    driver = source / "config_src/drivers/solo_driver/MOM_driver.F90"
    code = driver.read_text()
    assert code.index('call initialize_MOM(') < code.index('if (Time >= Time_end)') < code.index('do while ((ns < nmax)')
    assert code.index('call surface_forcing_init') < code.index('if (Time >= Time_end)')
    assert 'if (Time >= Time_end)' in code
    if width == 5:
        renewed = read(case.parent / "WP5_5X5_AUTHORITY.json")
        assert renewed["case"] == case.name
    native = PARAMETERS.replace('WIND_CONFIG = "none"', 'WIND_CONFIG = "zero"')
    if width == 5:
        for key in ("NIGLOBAL", "NJGLOBAL"):
            native = native.replace(f"{key} = 3", f"{key} = 5")
        for key in ("LENLON", "LENLAT"):
            native = native.replace(f"{key} = 15.0", f"{key} = 25.0")
        native += "NIHALO = 4\nNJHALO = 4\n"
    native += 'SOUTHLAT = 0.0\nSAVE_INITIAL_CONDS = True\nIC_OUTPUT_FILE = "R32_IC"\nREGRIDDING_COORDINATE_MODE = "SIGMA"\n'
    tokens = dict(re.findall(r"^([A-Z_\d]+)\s*=\s*(.+)$", native, re.M))
    assert sum(1 for line in native.splitlines() if "=" in line) == len(tokens)
    assert tokens["DAYMAX"] == "0.0" and tokens["OBC_NUMBER_OF_SEGMENTS"] == "0"
    assert tokens["REENTRANT_X"] == tokens["REENTRANT_Y"] == "False"
    parameter_sources = {
        "grid": source / "src/initialization/MOM_grid_initialize.F90",
        "domain": source / "src/framework/MOM_domains.F90",
        "state": source / "src/initialization/MOM_state_initialization.F90",
        "core": source / "src/core/MOM.F90",
        "forcing": source / "config_src/drivers/solo_driver/MOM_surface_forcing.F90",
    }
    halo = ("NIHALO", "NJHALO")
    for size, name in zip(("NIGLOBAL", "NJGLOBAL"), halo, strict=True):
        assert int(tokens[size]) > int(tokens.get(name, 4))
    assert '"SOUTHLAT"' in parameter_sources["grid"].read_text()
    assert 'CS%wind_config) == "zero"' in parameter_sources["forcing"].read_text()
    (case / "MOM_input").write_text(native)
    (case / "input.nml").write_text(NML)
    (case / "diag_table").write_text('"ARCANA R32 geometry"\n1 1 1 0 0 0\n')
    (case / "source_request.txt").write_text("0.0 0.0\n")
    for name in ("INPUT", "RESTART"):
        (case / name).mkdir()
    with netcdf_file(case / "topog.nc", "w") as data:
        for axis in ("y", "x"):
            data.createDimension(axis, width)
            coord = data.createVariable(axis, "d", (axis,))
            coord[:] = 2.5 + 5.0 * np.arange(width)
            coord.units = b"m"
            coord.axis = axis.upper().encode()
        depth = np.zeros((width, width))
        depth[width//2, width//2] = 15
        field = data.createVariable("depth", "d", ("y", "x"))
        field.units = b"m"
        field[:] = depth
    with netcdf_file(case / "topog.nc", "r", mmap=False) as data:
        assert data.variables["depth"].data[width//2, width//2] == 15
        assert np.count_nonzero(data.variables["depth"].data) == 1
    ldd = iso(case, f"{LIBS} test -x {COMMAND} && ldd {COMMAND}", ((BUILD, "/build"),))
    assert "not found" not in ldd and all(x in ldd for x in ("libmpi", "libnetcdff", "libgfortran"))
    (case / "ldd.txt").write_text(ldd)
    gate = {
        "binary_sha256": sha(actual), "parser_sha256": parser_digest, "driver_sha256": sha(driver),
        "pinned_sources": {key: sha(path) for key, path in parameter_sources.items()},
        "target_domain": [width, width], "minimum_halo": 4, "cell_area_m2": 25,
        "source_selector": "n", "parameter_filename": "MOM_input",
        "native_case": "One rank and zero evolution. A deliberate end-time stop after initialization is admissible only with the native initial fields and closed topology.",
        "inputs": {name: sha(case / name) for name in ("MOM_input", "input.nml", "diag_table", "topog.nc", "source_request.txt")},
        "status": "PASS_STATIC_PRELAUNCH_CHECKS",
    }
    write(case / "PREFLIGHT.json", gate)
    return gate


def geometry(case, width):
    assert not (case / "PREFLIGHT.json").exists()
    stage(case, width)
    try:
        print(iso(case, f"{LIBS} exec {COMMAND}", ((BUILD, "/build"),)), end="")
    except subprocess.CalledProcessError as error:
        print(error.stdout, end="")
        raise SystemExit(error.returncode) from None


if __name__ == "__main__":
    geometry(Path.cwd(), int(sys.argv[1]))
