"""Supervise the R20 read-only ASPECT ABI probe in the existing private runtime."""
from hashlib import file_digest
import json
from pathlib import Path
import subprocess
import sys

from supervise import run

def main(evidence, state, checks, name):
    here = Path(__file__).resolve().parent
    source = here / "aspect"
    budget = json.loads((here / "aspect_build.json").read_text())
    output = evidence / name
    subprocess.run(["/usr/bin/sha256sum", "--status", "-c", checks], check=True)
    rooted = state / "containers/arcana-aspect-v310/ROOT"
    argv = [str(state / "bin/proot-x86_64-4_8_0"), "-r", str(rooted), "-b", "/proc",
            "-b", "/dev", "-b", f"{source}:/mnt", "-b", f"{output}:/tmp", "-w", "/tmp",
            "/bin/bash", "-ec",
            "cmake -S /mnt -B /tmp/build -DCMAKE_BUILD_TYPE=Release && cmake --build /tmp/build --parallel 1"]
    result = run(output, budget, argv, {"PROOT_NO_SECCOMP": "1", "HOME": "/tmp", "TMPDIR": "/tmp"})
    libs = list(output.glob("build/libarcana_r20_abi*.so"))
    hashes = {}
    for library in libs:
        with library.open("rb") as stream:
            hashes[library.name] = file_digest(stream, "sha256").hexdigest()
    (output / "abi.json").write_text(json.dumps({"shared_libraries": hashes, "supervisor": result,
                    "aspect_native_executions": 0}, indent=2) + "\n")

if __name__ == "__main__":
    main(*(Path(value).resolve() for value in sys.argv[1:4]), sys.argv[4])
