"""One isolated Gauss-5 uniform solve with a read-only Gauss-7 observer."""
import json
import os
from pathlib import Path
import shutil

from aspect_build import REPO, ROOT, TOOLS, sha


def run(work):
    base = REPO.parent / "ARCANA_WORLD_EVIDENCE/R6"
    r26 = REPO.parent / "ARCANA_R6_T0_R26_DELIVERY_NEW01/work/aspect_native"
    r23 = base / "R6_T0_P1R23_20261210_NEW01"
    build = work.parent / "aspect_build"
    pins = json.loads((build / "build_identity.json").read_text())["binary"]
    artifacts = {k: build / v["path_relative_to_build"] for k, v in pins.items()}
    for key, path in artifacts.items():
        if sha(path) != pins[key]["sha256"]:
            raise ValueError("Scoped Gauss-5 build drift")
    r23_pins = json.loads((r23 / "aspect_native_contract.json").read_text())["file_hashes"]
    pins_by_name = {Path(p).name: v for p, v in r23_pins.items()}
    pins_by_name["libarcana_r23_native.release.so"] = (r23 / "aspect_plugin.sha256").read_text().strip()
    for path in r26.glob("*.release.so"):
        if sha(path) != pins_by_name[path.name]:
            raise ValueError("Baseline observer drift")
        shutil.copyfile(path, work / path.name)
    copied = work / artifacts["Q7_observer"].name
    shutil.copyfile(artifacts["Q7_observer"], copied)
    source = (r26 / "input.prm").read_text()
    if "set Pressure normalization                 = no" not in source or "set Linear solver tolerance = 1e-6" not in source:
        raise ValueError("Baseline datum or tolerance changed")
    source = source.replace("./libarcana_r23_native.so", "./libarcana_r23_native.so, ./libarcana_r27_q7.so")
    source = source.replace("arcana g46 operator\n", "arcana g46 operator, arcana r27 q7 operator\n")
    if source.count("arcana r27 q7 operator") != 1:
        raise ValueError("Read-only Gauss-7 observer unresolved")
    (work / "input.prm").write_text(source)
    env = os.environ | {"PROOT_NO_SECCOMP": "1", "ARCANA_G46_MATRIX": "1"}
    proot = TOOLS / "bin/proot-x86_64-4_8_0"
    exe = "/home/dealii/aspect/" + str(artifacts["core"].relative_to(build / "aspect"))
    command = [str(proot), "-r", str(ROOT), "-b", "/dev", "-b", "/proc",
               "-b", f"{build / 'aspect'}:/home/dealii/aspect", "-b", f"{work}:/mnt", "-w", "/mnt",
               "/bin/bash", "-ec",
               'ldd "$1" > loader.txt && ! grep -q "not found" loader.txt && '
               'exec mpirun --bind-to none --mca pml ob1 --mca btl self,vader '
               '--mca btl_vader_single_copy_mechanism none -np 1 "$1" input.prm', "arcana", exe]
    os.execve(proot, command, env)



if __name__ == "__main__":
    run(Path.cwd())
