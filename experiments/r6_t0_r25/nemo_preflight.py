"""Check the exact NEMO source and archived restart schema without an integration."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from scipy.io import netcdf_file

PROPOSAL = json.loads(Path(__file__).with_name("nemo_run_proposal.json").read_text())
SOURCE = {
    "tests/C1D_ASICS/cpp_C1D_ASICS.fcm": ("key_linssh",),
    "src/OCE/DOM/domvvl.F90": ("ln_linssh", "dom_vvl_sf_update"),
    "src/OCE/DYN/dynspg_ts.F90": ("r1_rho0", "ssh_frc"),
    "src/OCE/TRA/eosbn2.F90": ("ln_TEOS10", "Absolute  Salinity"),
    "src/OCE/SBC/sbcmod.F90": ("sbc_rnf",),
    "src/OCE/SBC/sbcrnf.F90": ("ln_rnf_sal", "sn_s_rnf", "r1_rho0"),
    "src/OCE/TRA/trasbc.F90": ("emp(ji,jj)", "rnf_tsc_b", "sfx(ji,jj)"),
    "src/OCE/step.F90": ("dom_vvl_sf_update", "rst_write"),
    "src/OCE/IOM/restart.F90": ("'sshb'", "'sshn'", "'tb'", "'tn'", "'sb'", "'sn'"),
    "src/OCE/IOM/iom_nf90.F90": ("NF90_DOUBLE",),
    "src/OCE/TRD/trdtra.F90": ("ln_glo_trd",),
    "src/TOP/trcrst.F90": ("'TRN'", "'TRB'"),
}


def audit(source, evidence):
    def git(*args):
        return subprocess.check_output(["git", "-C", str(source), *args])

    commit = git("rev-parse", "HEAD").decode().strip()
    if commit != PROPOSAL["source_commit"]:
        raise ValueError("Pinned NEMO source HEAD mismatch")
    sources = {}
    for path, markers in SOURCE.items():
        committed = git("show", f"{commit}:{path}")
        if (source / path).read_bytes() != committed:
            raise ValueError(f"NEMO worktree source differs from pinned commit: {path}")
        lines = committed.decode().splitlines()
        observations = {mark: [i for i, line in enumerate(lines, 1)
                               if mark.casefold() in line.casefold()] for mark in markers}
        if not all(observations.values()):
            raise ValueError(f"Missing NEMO source markers: {path}")
        sources[path] = {"sha256": hashlib.sha256(committed).hexdigest(),
                         "line_numbers": observations}
    manifest_path = evidence / "MANIFEST.json"
    r24 = Path(__file__).resolve().parents[1] / "r6_t0_r24/receipt.json"
    expected = json.loads(r24.read_text())["verified_parents"]["21"]["manifest_sha256"]
    if hashlib.sha256(manifest_path.read_bytes()).hexdigest() != expected:
        raise ValueError("R21 manifest digest mismatch")
    manifest = json.loads(manifest_path.read_text())["files"]
    name = "nemo_run_NEW03/C1D_PAPA_00000240_restart.nc"
    restart = evidence / name
    with restart.open("rb") as stream:
        restart_sha = hashlib.file_digest(stream, "sha256").hexdigest()
    if restart_sha != manifest[name]:
        raise ValueError("R21 restart digest mismatch")
    with netcdf_file(restart, mmap=False) as dataset:
        fields = {k: {"dtype": v.data.dtype.name, "shape": list(v.data.shape)}
                  for k, v in sorted(dataset.variables.items())}
    required = {"sshb", "sshn", "tb", "tn", "sb", "sn"}
    if not required <= fields.keys() or any(fields[k]["dtype"] != "float64" for k in required):
        raise ValueError("Archived binary64 endpoint schema changed")
    old_config = source / "cfgs/PAPA_R21/cpp_PAPA_R21.fcm"
    if "key_linssh" not in old_config.read_text().split():
        raise ValueError("R21 PAPA build key mismatch")
    return {
        "source_commit": commit, "source_checks": sources,
        "archived_PAPA_restart_sha256": restart_sha, "archived_PAPA_fields": fields,
        "volume": "CANDIDATE_NONLINEAR_VVL_OCEAN_GEOMETRY_SEPARATE_BUILD_REQUIRED",
        "surface_and_runoff": "VOLUME_AND_SALINITY_TENDENCY_PATHS_USE_RHO0",
        "eos": "TEOS10_CT_SA_AVAILABLE_COMPOSITION_AUTHORITY_AND_PHYSICAL_STORAGE_STILL_REQUIRED",
        "physical_salt_mass": "BLOCKED_NO_INDEPENDENT_PROGNOSTIC_WATER_AND_SPECIES_MASSES",
        "native_initial_binary64": "MISSING_HISTORICAL_PAPA",
        "old_verdict": "PASS_RECONSTRUCTED_SP_ONLY",
        "old_salt_failures": ["R21", "R22"],
        "global_trends": "DISABLED_IN_PROPOSAL_PREVIOUS_UNALLOCATED_R3T",
        "runtime": "EXISTING_PAPA_LAUNCHER_TARGET_UNAVAILABLE" if not (old_config.parent / "EXP00/nemo").exists() else
                   "EXISTING_FIXED_VOLUME_EXECUTABLE_OUTSIDE_PROPOSAL",
        "native_invocations": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("r21_evidence", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = audit(args.source.resolve(), args.r21_evidence.resolve())
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
