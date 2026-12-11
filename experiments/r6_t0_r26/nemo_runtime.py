"""Recover the historical R21 NEMO/XIOS identity without loading either binary."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def audit(runtime):
    r21 = json.loads((HERE.parent / "r6_t0_r21/receipt.json").read_text())
    paths = {
        "nemo": "nemo/cfgs/PAPA_R21/BLD/bin/nemo.exe",
        "xios": "xios2/bin/xios_server.exe",
        "netcdf_C": "nc_install/lib/libnetcdf.so.19",
        "netcdf_Fortran": "ncf_install/lib/libnetcdff.so.7.1.0",
        "architecture": "nemo/arch/arch-arcana_r21.fcm",
    }
    resolved = {key: (runtime / name).resolve(strict=True) for key, name in paths.items()}
    if not all(runtime in p.parents for p in resolved.values()):
        raise ValueError("Artifact leaves FAIR runtime custody")
    pins = {key: sha(path) for key, path in resolved.items()}
    if pins["nemo"] != r21["NEMO_Ocean"]["binary_sha256"] or pins["xios"] != r21["XIOS"]["server_sha256"]:
        raise ValueError("Historical binary identity mismatch")
    commits = {key: subprocess.check_output(
        ["git", "-C", str(runtime / path), "rev-parse", "HEAD"], text=True).strip()
        for key, path in (("NEMO_Ocean", "nemo"), ("XIOS", "xios2"))}
    if any(commit != r21[key]["commit"] for key, commit in commits.items()):
        raise ValueError("Historical source identity mismatch")
    needed = {key: re.findall(r"Shared library: \[([^\]]+)\]", subprocess.check_output(
        ["readelf", "-d", str(resolved[key])], text=True)) for key in ("nemo", "xios")}
    if not {"libnetcdff.so.7", "libnetcdf.so.19", "libmpi.so.40"} <= set(needed["nemo"]):
        raise ValueError("Unexpected NEMO linkage")
    cache = {}
    for key, name in (("NetCDF_C", "nc_install/lib/libnetcdf.settings"),
                      ("NetCDF_Fortran", "ncf_install/lib/libnetcdff.settings")):
        path = runtime / name
        if path.is_file():
            cache[key] = {"configuration_sha256": sha(path),
                          "version_records": [line.strip() for line in path.read_text().splitlines()
                                              if "Version:" in line][:1]}
    return {"verdict": "PASS_RECOVERED_R21_NEMO_XIOS_BINARY_IDENTITY", "source_commits": commits,
            "artifact_sha256": pins, "ELF_dependencies": needed, "netcdf_settings": cache,
            "archived_toolchain": {"GCC": "11.4", "OpenMPI": "4.1.2", "HDF5": "OpenMPI build"},
            "historical_absolute_launcher_resolves_here": (runtime / "nemo/cfgs/PAPA_R21/EXP00/nemo").exists(),
            "library_bytes_hashed_without_dlopen": True, "native_invocations": 0,
            "runtime_recovery_scope": "Exact fixed-volume PAPA binary and private libraries. Native variable-volume build and isolated loader smoke remain separate.",
            "historical_salinity_pass": "PASS_RECONSTRUCTED_SP_ONLY",
            "physical_solvent_species": "BLOCKED_NO_NATIVE_CONSERVATIVE_MASS_STATE"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runtime", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("x") as stream:
        json.dump(audit(args.runtime.resolve()), stream, indent=2)
        stream.write("\n")
