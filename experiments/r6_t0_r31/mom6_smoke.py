"""Load the pinned executable and observe its zero-evolution initialization."""
from pathlib import Path
import subprocess
import sys

import numpy as np
from scipy.io import netcdf_file

from identity import read, require, sha, write
from mom6_driver import iso

PARAMETERS = """NIGLOBAL = 3
NJGLOBAL = 3
NK = 3
LAYOUT = 1,1
GRID_CONFIG = "cartesian"
AXIS_UNITS = "m"
LENLON = 15.0
LENLAT = 15.0
REENTRANT_X = False
REENTRANT_Y = False
OBC_NUMBER_OF_SEGMENTS = 0
TOPO_CONFIG = "file"
TOPO_FILE = "topog.nc"
TOPO_VARNAME = "depth"
MINIMUM_DEPTH = 0.1
MAXIMUM_DEPTH = 15.0
COORD_CONFIG = "ALE"
THICKNESS_CONFIG = "uniform"
VELOCITY_CONFIG = "zero"
TS_CONFIG = "linear"
T_TOP = 10.0
T_RANGE = 0.0
S_TOP = 35.0
S_RANGE = 0.0
ENABLE_THERMODYNAMICS = True
BOUSSINESQ = False
EQN_OF_STATE = "TEOS10"
SPLIT = False
BUOY_CONFIG = "USER"
WIND_CONFIG = "none"
DT = 60.0
DT_FORCING = 60.0
DT_THERM = 60.0
TIMEUNIT = 1.0
DAYMAX = 0.0
RESTART_CONTROL = -1
WRITE_GEOM = 1
WRITE_CPU_STEPS = 0
"""


def main(action, case):
    work = case.parent
    require(work, "WP2")
    build = work / "build_mom6"
    identity = read(build / "identity.json")
    binary = build / "mom-build" / identity["MOM6_binary_name"]
    assert sha(binary) == identity["MOM6_binary_sha256"]
    libs = "export LD_LIBRARY_PATH=/runtime/ncf_install/lib:/runtime/nc_install/lib;"
    executable = "/build/mom-build/MOM6"
    mount = ((build, "/build"),)
    if action == "loader":
        output = iso(case, f"{libs} test -x {executable} && ldd {executable}", mount)
        (case / "ldd.txt").write_text(output)
        assert "not found" not in output and all(s in output for s in ("libmpi", "libnetcdff", "libgfortran"))
        write(case / "report.json", {"verdict": "PASS_LOADER", "binary_sha256": sha(binary),
                                      "loader_observation_sha256": sha(case / "ldd.txt")})
        return
    assert read(work / "mom6_loader/report.json")["binary_sha256"] == sha(binary)
    (case / "MOM_input").write_text(PARAMETERS)
    (case / "input.nml").write_text("""&MOM_input_nml
 input_filename = 'MOM_input'
/
&ocean_solo_nml
 date_init = 1,1,1,0,0,0
 calendar = 'NOLEAP'
/
&fms2_io_nml
/
""")
    (case / "diag_table").write_text('"R31 zero-evolution geometry"\n1 1 1 0 0 0\n')
    (case / "source_request.txt").write_text("0.0 0.0\n")
    (case / "RESTART").mkdir()
    with netcdf_file(case / "topog.nc", "w") as data:
        for axis in ("y", "x"):
            data.createDimension(axis, 3)
            data.createVariable(axis, "d", (axis,))[:] = [2.5, 7.5, 12.5]
        depth = np.zeros((3, 3))
        depth[1, 1] = 15
        field = data.createVariable("depth", "d", ("y", "x"))
        field.units = b"m"
        field[:] = depth
    try:
        print(iso(case, f"{libs} {executable}", mount), end="")
    except subprocess.CalledProcessError as error:
        print(error.stdout, end="")
        raise


if __name__ == "__main__":
    main(sys.argv[1], Path.cwd())
