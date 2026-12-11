"""Build and run the bounded R27 ExoPlaSim pressure-memory experiment."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "r6_t0_r26"))
from exo_trace_build import edit_main, edit_restart, sha
sys.path.insert(0, str(HERE.parent / "r6_t0_r21"))
from exo_continue import native, payload

R20 = REPO.parent / "ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1R20_20261130_NEW01"
PARENT = R20 / "private_runtime/exoplasim-3.4.2/exoplasim/plasim"
GLACIER_SHA = "39421da92363969159a3bdf5800d57b771a1ca753f56e59368bba744d5a620be"
MAIN_SHA = "04fd8941a51b9b70cf07791b54bcde33d40deebf7e19d0e60c5eb053748b9129"
OLD = "        call mpscsp(sp,spm,1)"
NEW = "        if (nrestart == 0 .or. nspinit > 0) call mpscsp(sp,spm,1)"


def patch_glacier(source):
    if source.splitlines()[196] != OLD or source.splitlines()[267] != OLD or source.count(OLD) != 2:
        raise ValueError("Both original initializer writes must match exactly")
    return source.replace(OLD, NEW)


def build(root):
    original = PARENT / "bld"
    if sha(original / "glaciermod.f90") != GLACIER_SHA or sha(original / "plasim.f90") != MAIN_SHA:
        raise ValueError("Pinned ExoPlaSim source changed")
    old_exe = PARENT / "run/most_plasim_t21_l10_p1.x"
    settings = json.loads((HERE.parent / "r6_t0_r21/exo_contract.json").read_text())
    if sha(old_exe) != settings["exe_sha256"]:
        raise ValueError("Original runtime does not match R21/R26")
    compiler = subprocess.check_output(["gfortran", "-dumpfullversion"], text=True).strip()
    if compiler != "13.3.0":
        raise ValueError("Original compiler version required for this comparison")
    identities = {}
    for kind in ("control", "traced"):
        dst = root / kind
        shutil.copytree(original, dst, copy_function=shutil.copy2)
        source = dst / "glaciermod.f90"
        source.write_text(patch_glacier(source.read_text()))
        edits = {"glaciermod.f90": sha(source)}
        if kind == "traced":
            for name, patch in (("plasim.f90", edit_main), ("restartmod.f90", edit_restart)):
                path = dst / name
                path.write_text(patch(path.read_text()))
                edits[name] = sha(path)
        # One serial compiler slot for each declared variant; native runs
        # subsequently retain the same one-CPU topology as R26.
        subprocess.run(["make", "-j1", "OCEANCOUP=cpl_stub", "plasim.x"], cwd=dst, check=True)
        identities[kind] = {"binary_sha256": sha(dst / "plasim.x"), "edited_source_sha256": edits}
    outcome = {"original_binary_sha256": sha(old_exe), "glacier_source_sha256": GLACIER_SHA,
               "compiler": compiler, "variants": identities,
               "cold_start_source_truth_table": {"cold_start": "copy_current_sp_to_spm",
                   "restart_with_explicit_pressure_initialization": "copy_current_sp_to_spm",
                   "restart_with_restored_pressure_memory": "preserve_spm"},
               "glacier_paths_changed": ["enabled branch, line 197", "disabled branch, line 268"],
               "cold_start_native_invocations": 0}
    (root / "build_identity.json").write_text(json.dumps(outcome, indent=2) + "\n")


def run(arm, kind, work):
    cfg = json.loads((HERE / "contract.json").read_text())
    if "ratifying all" not in cfg["authorial_binding"] or arm not in {"continuous", "split", "resumed"}:
        raise ValueError("Unratified native schedule")
    config = R20 / "exo_native_NEW01/MOST_EXP_crashed"
    settings = json.loads((HERE.parent / "r6_t0_r21/exo_contract.json").read_text())
    parent_manifest = REPO.parent / "ARCANA_R6_T0_R20_DELIVERY_NEW01/extracted/R6_T0_P1R20_20261130_NEW01"
    if sha(parent_manifest / "MANIFEST.json") != settings["parent_manifest_sha256"]:
        raise ValueError("R20 parent manifest drift")
    build_root = work.parent / "exo_build"
    certified = json.loads((build_root / "build_identity.json").read_text())
    exe = build_root / kind / "plasim.x"
    if sha(exe) != certified["variants"][kind]["binary_sha256"]:
        raise ValueError("R27 provider identity drift")
    payload(config, parent_manifest, exe)
    restart = config / "MOST_REST.00000"
    if sha(restart) != settings["parent_checkpoint_sha256"]:
        raise ValueError("Parent restart drift")
    count = {"continuous": 161, "split": 160, "resumed": 1}[arm]
    if arm == "resumed":
        source = work.parent / f"exo_split_{kind}"
        status = json.loads((source / "RUN_EXIT.json").read_text())
        if status["exit_code"] or status["remaining"] or status["timeout"]:
            raise ValueError("Split writer did not finish cleanly")
        restart = source / "model/plasim_status"
    native(work / "model", config, restart, exe, count)


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build(Path.cwd())
    elif sys.argv[1] == "run":
        run(*sys.argv[2:], Path.cwd())
    else:
        raise ValueError("Unknown ExoPlaSim action")
