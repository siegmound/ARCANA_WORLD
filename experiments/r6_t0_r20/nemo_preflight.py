"""Record prerequisites for the stock NEMO Ocean C1D_PAPA configuration."""
from hashlib import file_digest
import json
from pathlib import Path
import shutil
import subprocess
import sys

from supervise import run

def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()

def main(evidence, container):
    contract = json.loads(Path(__file__).with_name("nemo_contract.json").read_text())
    source = evidence / "private_runtime/nemo"
    ref = source / "cfgs/C1D_PAPA"
    commit = subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"], text=True).strip()
    if commit != contract["commit"]:
        raise ValueError("NEMO pin mismatch")
    output = evidence / "nemo_preflight_NEW01"
    if (output / "RUN_EXIT.json").is_file():
        result = json.loads((output / "RUN_EXIT.json").read_text())
    else:
        result = run(output, contract, ["/bin/bash", "-c",
            'cd "$1" && exec ./makenemo -r C1D_PAPA -n ARCANA_PAPA -m linux_gfortran -j 0',
            "nemo-preflight", str(source)])
    keys = (ref / "cpp_C1D_PAPA.fcm").read_text().split()
    if "key_xios" not in keys:
        raise ValueError("Expected stock key_xios")
    inputs = {stem: [p.name for p in (ref / "EXPREF").glob(f"{stem}*.nc")]
              for stem in contract["input_stems"]}
    xios = [str(p.relative_to(container)) for pattern in ("libxios*", "xios.mod")
            for p in container.rglob(pattern)]
    files = [source / "LICENSE", ref / "cpp_C1D_PAPA.fcm", ref / "EXPREF/namelist_cfg",
             ref / "EXPREF/iodef.xml", source / "arch/arch-linux_gfortran.fcm"]
    report = {"commit": commit, "files_sha256": {str(p.relative_to(source)): sha(p) for p in files},
              "license_first_lines": (source / "LICENSE").read_text(encoding="latin-1").splitlines()[:8],
              "stock_cpp": keys, "host_tools": {key: shutil.which(key) for key in ("gfortran", "mpif90", "nc-config", "nf-config")},
              "private_container_tools": {key: (container / f"usr/bin/{key}").is_file()
                                          for key in ("mpif90", "nc-config", "nf-config")},
              "xios_artifacts": xios, "configuration_inputs": inputs, "dry_supervisor": result,
              "status": "BLOCKED_STOCK_XIOS_ABI_UNVERIFIED_AND_PAPA_NETCDF_INPUTS_UNBOUND",
              "native_solve": False, "GSW": "R19 eighteen fixed conversions reused by reference only"}
    with (output / "preflight.json").open("x") as stream:
        json.dump(report, stream, indent=2)

if __name__ == "__main__":
    main(*(Path(value).resolve() for value in sys.argv[1:]))
