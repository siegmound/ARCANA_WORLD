"""Bind the real PAPA input arrays and their time support to NEMO 4.2.0."""
from datetime import datetime, timedelta
from io import BytesIO
import json
from pathlib import Path
import sys
import tarfile
import numpy as np
from scipy.io import netcdf_file

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r20"))
from launch_exo import sha
from nemo_inputs import EXPECTED

def main(archive, evidence):
    contract = json.loads((HERE/"papa_contract.json").read_text())
    if sha(archive) != contract["archive_sha256"]:
        raise ValueError("PAPA v4.0 source digest mismatch")
    output = evidence/"private_runtime/papa_input"
    output.mkdir()
    details = {}
    with tarfile.open(archive, "r") as bundle:
        if set(bundle.getnames()) != set(EXPECTED):
            raise ValueError("Unexpected PAPA member")
        for name, keys in EXPECTED.items():
            raw = bundle.extractfile(name).read()
            dest = output/name
            dest.write_bytes(raw)
            item = {"sha256": sha(dest), "variables": {}}
            with netcdf_file(BytesIO(raw), "r", mmap=False) as data:
                for key in keys:
                    col = data.variables[key]
                    if not np.isfinite(col.data).all():
                        raise ValueError(f"Nonfinite {name} field {key}")
                    item["variables"][key] = {
                        "shape": col.shape, "units": getattr(col,"units",b"").decode() or None,
                        "range": [float(np.min(col.data)),float(np.max(col.data))]}
                if name.startswith("forcing"):
                    col = data.variables["time"]
                    units = col.units.decode()
                    year = int(name[-7:-3])
                    origin = datetime.strptime(units.removeprefix("hours since "), "%Y-%m-%d %H:%M:%S")
                    if origin != datetime(year,1,1) or not np.array_equal(np.diff(col.data), np.full(2919,3)):
                        raise ValueError(f"PAPA forcing timestep {name}")
                    item["first"] = (origin+timedelta(hours=float(col.data[0]))).isoformat()
                    item["last"] = (origin+timedelta(hours=float(col.data[-1]))).isoformat()
                    item["calendar_attribute"] = getattr(col,"calendar",b"").decode() or None
                if name.startswith("init"):
                    clock = data.variables["time_counter"]
                    origin = datetime.fromisoformat(clock.units.decode().removeprefix("days since "))
                    item["init_time"] = (origin+timedelta(days=float(clock.data[0]))).isoformat()
                    assert data.variables["votemper"].shape == (1,75,3,3)
                    assert data.variables["vosaline"].shape == (1,75,3,3)
            details[name] = item
    if not (details["forcing_C1D_PAPA_y2010.nc"]["first"] <= contract["start"] <=
            details["forcing_C1D_PAPA_y2010.nc"]["last"]):
        raise ValueError("PAPA runtime interval out of range")
    with (evidence/"papa_inputs.json").open("x") as stream:
        json.dump({"members":details, "archive_sha256":sha(archive), "preflight":"PASS_NAMELIST_SCHEMA_AND_TIME",
                   "units_policy":"Missing file attributes retained as null. Native namelist/data readers and EOS80 define run semantics. No modifications to input files.",
                   "semantics":{"temperature":"EOS80 potential temperature, degC","salinity":"practical salinity",
                                "wnd":"m/s at 10 m", "air_temperature":"K", "pressure":"Pa",
                                "forcing_time":"Regular three-hour, two non-leap years; exact positions retained",
                                "geometry":"75 source levels, 3x3 with halo; native central 1x1 column",
                                "free_surface":"linear; cell thickness fixed, not a changing-layer freshwater stock"}},
                  stream,indent=2)

if __name__ == "__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
