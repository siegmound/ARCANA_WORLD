"""Read the released PAPA v4.0 candidate inputs without running NEMO."""
from io import BytesIO
import json
from pathlib import Path
import sys
import tarfile

import numpy as np
from scipy.io import netcdf_file
from launch_exo import sha

PAPA = "63fd789d9e82e43af2a6b49a3eed823d287b2ae475e37a68961b10f89647a953"
EXPECTED = {"chlorophyll_PAPASTATION.nc": ("CHLA",),
            "init_PAPASTATION_m06d15.nc": ("votemper", "vosaline")}
FORCING = ("sowinu10", "sowinv10", "sosudosw", "sosudolw", "sotemair", "sohumspe", "sowaprec", "sososnow", "somslpre")
EXPECTED.update({f"forcing_C1D_PAPA_y{year}.nc": FORCING for year in (2010, 2011)})

def main(path, output):
    if sha(path) != PAPA:
        raise ValueError("PAPA archive digest")
    members = {}
    with tarfile.open(path, "r:") as archive:
        if set(archive.getnames()) != set(EXPECTED):
            raise ValueError("PAPA manifest")
        for name, keys in EXPECTED.items():
            raw = archive.extractfile(name).read()
            with netcdf_file(BytesIO(raw), "r", mmap=False) as data:
                assert set(keys) <= set(data.variables), (name, keys, data.variables.keys())
                keys = tuple(keys) + tuple(k for k in data.variables if "time" in k.lower())
                fields = {}
                for key in dict.fromkeys(keys):
                    var = data.variables[key]
                    flat = np.asarray(var.data).ravel()
                    fields[key] = {"shape": var.shape, "dimensions": var.dimensions,
                        "units": getattr(var, "units", b"").decode("latin-1"),
                        "long_name": getattr(var, "long_name", b"").decode("latin-1"),
                        "finite_count": int(np.isfinite(flat).sum()), "size": len(flat)}
                    if "time" in key.lower() and len(flat) > 1:
                        fields[key]["unique_deltas"] = np.unique(np.diff(flat)).tolist()
                members[name] = {"bytes": len(raw), "fields": fields}
    with output.open("x") as stream:
        json.dump({"archive_sha256": PAPA, "source": "https://zenodo.org/records/3767939",
                   "fields": members, "scope": "Released v4.0 candidate matching the 4.2.0 stock stems and variables, never executed",
                   "remaining_gate": "Validate full time and boundary semantics under pinned XIOS/MPI/netCDF ABI"}, stream, indent=2)

if __name__ == "__main__":
    main(*(Path(value).resolve() for value in sys.argv[1:]))
