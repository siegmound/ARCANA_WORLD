"""Run at most one reviewed ASPECT R26 manufactured datum-no invocation."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def launch(work):
    cfg = json.loads((HERE / "native_contract.json").read_text())
    if not cfg["ASPECT"]["ratified"]:
        raise ValueError("Missing explicit datum ratification")
    base = REPO.parent
    evidence = base / "ARCANA_WORLD_EVIDENCE/R6"
    r23 = evidence / "R6_T0_P1R23_20261210_NEW01"
    old = r23 / "aspect_native_control"
    runtime = evidence / "R6_G45_DISTRIBUTED_AMR_CBF_20261128_NEW01/native_runtime"
    historical = json.loads((HERE.parent / "r6_t0_r25/receipt.json").read_text())
    pins = historical["read_only_native_identity"]["ASPECT_3.2.0_pre"]["matched_R23_runtime_sha256"]
    if any(sha(runtime / "bin" / name) != checksum for name, checksum in pins.items()):
        raise ValueError("ASPECT binary or MPI drift")
    source = (old / "input.prm").read_text()
    modified, count = re.subn(r"(?m)^(set Pressure normalization\s*= )surface$", r"\g<1>no", source)
    if count != 1 or source.count("set Linear solver tolerance = 1e-6") != 1:
        raise ValueError("Unexpected baseline datum or solver tolerance")
    pins23 = json.loads((r23 / "aspect_native_contract.json").read_text())["file_hashes"]
    archived = next(Path(k) for k in pins23 if k.endswith("/aspect_uniform_NEW03/input.prm"))
    if sha(archived) != pins23[str(archived)] or source != archived.read_text().replace(
            "./libarcana_r22_native.so", "./libarcana_r22_native.so, ./libarcana_r23_native.so"):
        raise ValueError("ASPECT parameter parent drift")
    plugin_pin = (r23 / "aspect_plugin.sha256").read_text().strip()
    for path in sorted(old.glob("*.release.so")):
        expected = plugin_pin if "r23_native" in path.name else pins23[str(archived.parent / path.name)]
        if sha(path) != expected:
            raise ValueError("ASPECT observer identity drift")
        shutil.copyfile(path, work / path.name)
    (work / "input.prm").write_text(modified)
    root = base / "ARCANA_ASPECT_TOOLS/udocker-state/containers/arcana-aspect-v310/ROOT"
    loader = os.environ.copy()
    loader.update(OPAL_PREFIX=str(runtime), LD_LIBRARY_PATH=str(runtime / "lib"),
                  OMPI_MCA_btl="self,vader", OMPI_MCA_btl_vader_single_copy_mechanism="none",
                  OMPI_MCA_mca_base_component_path=str(root / "usr/lib/x86_64-linux-gnu/openmpi/lib/openmpi3"),
                  ARCANA_G46_MATRIX="1")
    mpi = runtime / "bin/orterun"
    os.chdir(work)
    os.execve(mpi, [str(mpi), "-np", "1", "--bind-to", "none",
                    str(runtime / "bin/aspect-release"), "input.prm"], loader)


if __name__ == "__main__":
    launch(Path.cwd())
