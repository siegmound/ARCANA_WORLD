"""Invoke one frozen build or test in the isolated FAIR GNU/OpenMPI toolchain."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "r6_t0_r20"))
from supervise import run

def main(evidence, stage):
    toolchain = (REPO.parent / "ARCANA_ASPECT_TOOLS/udocker-state").resolve()
    root = toolchain / "containers/arcana-aspect-v310/ROOT"
    output = evidence / stage
    contract = json.loads((HERE / "ocean_budget.json").read_text())
    stem = stage.split("_NEW")[0]
    argv = [str(toolchain / "bin/proot-x86_64-4_8_0"), "-r", str(root), "-b", "/proc", "-b", "/dev",
            "-b", f"{evidence}/private_runtime:/mnt", "-b", f"{HERE}:/opt", "-b", f"{output}:/tmp",
            "-w", "/tmp", "/bin/bash", f"/opt/{stem}.sh"]
    status = run(output, contract[stem], argv, {"PROOT_NO_SECCOMP": "1", "HOME": "/tmp", "TMPDIR": "/tmp"})
    if status["exit_code"] or status["remaining"] or status["timeout"]:
        raise RuntimeError(f"Outcome preserved at {output}: {status['exit_code']}")

if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2])
