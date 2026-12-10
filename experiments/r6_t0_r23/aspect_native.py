"""Build and run the bounded native R23 observer on the sealed R22 coupon."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "r6_t0_r20"))
from launch_exo import sha
from supervise import run

TOOLS = REPO.parent / "ARCANA_ASPECT_TOOLS/udocker-state"
ROOT = TOOLS / "containers/arcana-aspect-v310/ROOT"


def checked_execution(work, action, archive, contract):
    for name, digest in contract["file_hashes"].items():
        if sha(Path(name)) != digest:
            raise ValueError(f"Native input identity drift: {name}")
    if subprocess.check_output(["git", "-C", str(ROOT / "home/dealii/aspect"), "rev-parse", "HEAD"], text=True).strip() != "30eb77ee5da186137d436dbad35c6cb3cab64b69":
        raise ValueError("Native ASPECT source drift")
    runtime = work.parent / "R6_G45_DISTRIBUTED_AMR_CBF_20261128_NEW01/native_runtime"
    if sha(runtime / "bin/aspect-release") != "47570bbff1022875655842aaf392452d743e8ce1cd10a8bd2231d87469ead43e":
        raise ValueError("Unexpected ASPECT binary")
    if action == "build":
        out = work / "aspect_build"
        command = [str(TOOLS / "bin/proot-x86_64-4_8_0"), "-r", str(ROOT), "-b", "/proc", "-b", "/dev",
                   "-b", f"{HERE / 'aspect'}:/mnt", "-b", f"{out}:/tmp", "-w", "/tmp",
                   "/bin/bash", "-ec",
                   "cmake -S /mnt -B /tmp/build -DCMAKE_BUILD_TYPE=Release && cmake --build /tmp/build --parallel 1"]
        env = {"PROOT_NO_SECCOMP": "1", "HOME": "/tmp", "TMPDIR": "/tmp"}
    else:
        out = work / f"aspect_native_{action}"
        plugin = work / "aspect_build/build/libarcana_r23_native.release.so"
        if sha(plugin) != (work / "aspect_plugin.sha256").read_text().strip():
            raise ValueError("Observer build identity drift")
        command = [sys.executable, __file__, "--native", str(out), str(archive), str(runtime), str(plugin), action]
        env = {"OPAL_PREFIX": str(runtime), "OMPI_MCA_btl": "self,vader",
               "OMPI_MCA_btl_vader_single_copy_mechanism": "none", "ARCANA_G46_MATRIX": "1"}
    result = run(out, contract["budget"], command, env)
    if result["exit_code"] or result["remaining"]:
        raise RuntimeError(f"ASPECT {action} failed")
    if action == "build":
        (work / "aspect_plugin.sha256").write_text(sha(out / "build/libarcana_r23_native.release.so") + "\n")


def native(out, archive, runtime, plugin, action):
    for name in ("libhollow_sphere.release.so", "libarcana_g45.release.so",
                 "libarcana_g46.release.so", "libarcana_r22_native.release.so"):
        shutil.copyfile(archive / name, out / name)
    shutil.copyfile(plugin, out / plugin.name)
    source = (archive / "input.prm").read_text()
    old = "./libarcana_r22_native.so"
    if source.count(old) != 1 or source.count("set Linear solver tolerance = 1e-6") != 1:
        raise ValueError("Unexpected R22 input")
    source = source.replace(old, old + ", ./libarcana_r23_native.so")
    if action == "tighter":
        source = source.replace("set Linear solver tolerance = 1e-6", "set Linear solver tolerance = 1e-8")
    (out / "input.prm").write_text(source)
    os.chdir(out)
    loader = os.environ.copy()
    loader.update(LD_LIBRARY_PATH=str(runtime / "lib"),
                  OMPI_MCA_mca_base_component_path=str(ROOT / "usr/lib/x86_64-linux-gnu/openmpi/lib/openmpi3"))
    mpi = runtime / "bin/orterun"
    os.execve(mpi, [str(mpi), "-np", "1", "--bind-to", "none", str(runtime / "bin/aspect-release"), "input.prm"], loader)


if __name__ == "__main__":
    if sys.argv[1] == "--native":
        native(*(Path(arg).resolve() for arg in sys.argv[2:6]), sys.argv[6])
    else:
        work, archive = (Path(arg).resolve() for arg in sys.argv[1:3])
        action = sys.argv[3]
        if action not in {"build", "control", "tighter"}:
            raise ValueError("Unknown native action")
        if action == "tighter" and not json.loads((work / "aspect_live_comparison.json").read_text())["tighter_authorized_by_contract"]:
            raise ValueError("Control does not meet the tighter-run predicate")
        checked_execution(work, action, archive, json.loads((work / "aspect_native_contract.json").read_text()))
