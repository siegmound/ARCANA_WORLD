"""Run only bounded same-runtime continuations from the immutable R20 restart."""
import json
from pathlib import Path
import re
import shutil
import sys
import subprocess

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r20"))
from launch_exo import sha
from supervise import run

def payload(parent, root, exe):
    manifest = json.loads((root / "MANIFEST.json").read_text())["files"]
    for path in sorted(parent.glob("*namelist")):
        name = f"exo_native_NEW01/MOST_EXP_crashed/{path.name}"
        if manifest[name] != sha(path):
            raise ValueError(f"R20 configuration digest mismatch: {path.name}")
    if not exe.is_file():
        raise ValueError("Missing compiled ExoPlaSim")

def step(output, config, restart, exe, count, budget):
    work = output / "model"
    return run(output, budget, [sys.executable, str(HERE / Path(__file__).name), "--native",
                               str(work), str(config), str(restart), str(exe), str(count)])

def native(work, config, restart, exe, count):
    work.mkdir()
    for path in config.glob("*namelist"):
        shutil.copyfile(path, work / path.name)
    shutil.copyfile(restart, work / "plasim_restart")
    namelist = work / "plasim_namelist"
    source = namelist.read_text()
    edits = {"N_RUN_YEARS": 0, "N_RUN_MONTHS": 0, "N_RUN_DAYS": 0, "N_RUN_STEPS": count,
             "NSNAPSHOT": 1, "NSTPS": 159, "NENERGY": 1, "NENER3D": 1}
    for key, value in edits.items():
        pattern = rf"^\s*{key}\s*=.*$"
        source, matches = re.subn(pattern, f" {key} = {value}", source, flags=re.MULTILINE)
        if not matches:
            source = source.replace(" /END", f" {key} = {value}\n /END")
    namelist.write_text(source)
    subprocess.run([exe], cwd=work, check=True)
    if (work / "Abort_Message").exists() or not (work / "plasim_status").is_file():
        raise RuntimeError("ExoPlaSim did not produce the native continuation checkpoint")

def main(evidence, parent_evidence, root):
    contract = json.loads((HERE / "exo_contract.json").read_text())
    parent = parent_evidence / "exo_native_NEW01/MOST_EXP_crashed"
    checkpoint = parent / "MOST_REST.00000"
    exe = parent_evidence / "private_runtime/exoplasim-3.4.2/exoplasim/plasim/run/most_plasim_t21_l10_p1.x"
    for path, key in ((root / "MANIFEST.json", "parent_manifest_sha256"), (checkpoint, "parent_checkpoint_sha256"),
                      (exe, "exe_sha256")):
        if sha(path) != contract[key]:
            raise ValueError(f"R20 pin mismatch: {key}")
    payload(parent, root, exe)
    output = evidence / "exo_continue"
    output.mkdir()
    first = output / "split_a"
    for folder, restart, count in ((output / "continuous", checkpoint, 320), (first, checkpoint, 160),
                                   (output / "split_b", first / "model/plasim_status", 160)):
        status = step(folder, parent, restart, exe, count, contract)
        if status["exit_code"] or status["remaining"] or status["timeout"]:
            raise RuntimeError(f"Native continuation failed; archived in {folder}")

if __name__ == "__main__":
    if sys.argv[1] == "--native":
        native(*(Path(arg).resolve() for arg in sys.argv[2:6]), int(sys.argv[6]))
    else:
        main(*(Path(arg).resolve() for arg in sys.argv[1:]))
