"""Run one predeclared ExoPlaSim arm on R20/R21 sealed inputs."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "r6_t0_r21"))
from exo_continue import native, payload, sha


def run(arm, build):
    contract = json.loads((HERE / "native_contract.json").read_text())["ExoPlaSim"]
    if not contract["ratified"] or arm not in ("continuous", "resumed") or build not in ("control", "traced"):
        raise ValueError("Unratified ExoPlaSim schedule")
    base = REPO.parent
    custody = base / "ARCANA_WORLD_EVIDENCE/R6"
    r20 = custody / "R6_T0_P1R20_20261130_NEW01"
    config = r20 / "exo_native_NEW01/MOST_EXP_crashed"
    original = r20 / "private_runtime/exoplasim-3.4.2/exoplasim/plasim/run/most_plasim_t21_l10_p1.x"
    settings = json.loads((HERE.parent / "r6_t0_r21/exo_contract.json").read_text())
    r20_archive = base / "ARCANA_R6_T0_R20_DELIVERY_NEW01/extracted/R6_T0_P1R20_20261130_NEW01"
    if sha(original) != settings["exe_sha256"] or sha(r20_archive / "MANIFEST.json") != settings["parent_manifest_sha256"]:
        raise ValueError("Unbound ExoPlaSim inputs")
    payload(config, r20_archive, original)
    if arm == "continuous":
        restart, count = config / "MOST_REST.00000", 161
        expected = settings["parent_checkpoint_sha256"]
    else:
        r21 = base / "ARCANA_R6_T0_R21_DELIVERY_NEW01/extracted/R6_T0_P1R21_20261209_NEW01"
        manifest = r21 / "MANIFEST.json"
        if sha(manifest) != "839eb515271145be5f61bee335bc23291ab78903ca36905062455d813a07d64a":
            raise ValueError("Bad R21 manifest identity")
        relative = "exo_continue/split_a/model/plasim_status"
        restart, count = r21 / relative, 1
        expected = json.loads(manifest.read_text())["files"][relative]
    if sha(restart) != expected:
        raise ValueError("ExoPlaSim checkpoint drift")
    executable = original if build == "control" else Path.cwd().parent / "exo_build/runtime/plasim.x"
    if build == "traced":
        receipt = json.loads((executable.parent.parent / "build_identity.json").read_text())
        if sha(executable) != receipt["binary_sha256"]:
            raise ValueError("Traced runtime drift")
    native(Path.cwd() / "model", config, restart, executable, count)


if __name__ == "__main__":
    run(*sys.argv[1:])
