"""Verify the frozen source and executable, then delegate to the FAIR supervisor."""
from hashlib import file_digest
import json
from pathlib import Path
import sys

from supervise import run

def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()

def main(evidence, name):
    here = Path(__file__).resolve().parent
    contract_path = here / "exo_benchmark.json"
    contract = json.loads(contract_path.read_text())
    private = evidence / "private_runtime"
    source = private / "exoplasim-3.4.2"
    tarballs = list(private.glob("exoplasim-3.4.2.tar.gz"))
    if len(tarballs) != 1 or sha(tarballs[0]) != contract["source_sha256"]:
        raise ValueError("Frozen ExoPlaSim distribution digest mismatch")
    expected = (evidence / "exo_executable.sha256").read_text().split()[0]
    executable = source / "exoplasim/plasim/run/most_plasim_t21_l10_p1.x"
    if sha(executable) != expected:
        raise ValueError("ExoPlaSim executable digest mismatch")
    output = evidence / name
    deps = private / "deps"
    result = run(output, contract, [sys.executable, str(here / "exo_native.py"),
                str(contract_path), str(output)],
                {"PYTHONPATH": f"{source}:{deps}", "PATH": f"{deps / 'bin'}:/usr/bin:/bin"})
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), sys.argv[2])
