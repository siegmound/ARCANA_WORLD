"""Make a portable exact inventory from the selected R20 evidence and build traces."""
import json
from pathlib import Path
import shutil
import sys

from launch_exo import sha

def copy(src, dest):
    if src.name in {"job.json", "supervisor-input.json", "SUPERVISOR_COMMAND.json"}:
        # Keep command/budget provenance without the live process-ownership tag.
        text = src.read_text()
        try:
            value = json.loads(text)
        except ValueError:
            raise ValueError(f"Unrecognized supervisor identity: {src}")
        def redact(obj):
            if isinstance(obj, dict):
                return {k: ("<redacted>" if k in {"tag", "ARCANA_HPC_JOB"} else redact(v)) for k,v in obj.items()}
            if isinstance(obj, list):
                return [redact(v) for v in obj]
            return obj
        dest.write_text(json.dumps(redact(value), indent=2)+"\n")
    else:
        shutil.copyfile(src, dest)

def main(source, stage):
    stage.mkdir(parents=True)
    for path in sorted(source.rglob("*")):
        rel = path.relative_to(source)
        if rel.parts[0] == "private_runtime" or any(p in {"__pycache__", ".cache", ".config"} for p in rel.parts):
            continue
        if not path.is_file():
            continue
        if rel.parts[:2] == ("aspect_abi_NEW01", "build") and not (
                 path.name.startswith("libarcana_r20") or path.name in {"CMakeCache.txt", "link.txt", "flags.make"}):
            continue
        if "MOST_EXP_crashed" in rel.parts and not (
                "namelist" in path.name or path.name.startswith("MOST.") or path.name.startswith("MOST_DIAG.") or
                path.name.startswith("MOST_REST.") or path.name == "postprocess.log"):
            continue
        dest = stage / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        copy(path, dest)
    here = Path(__file__).resolve().parent
    for path in sorted(here.rglob("*")):
        if path.is_file() and path.suffix in {".json", ".py", ".md", ".cc", ".txt"} and path.name != "receipt.json":
            dest = stage / "code_snapshot" / path.relative_to(here)
            dest.parent.mkdir(parents=True, exist_ok=True)
            copy(path, dest)
    for rel in ("exoplasim-3.4.2.tar.gz", "nemo/LICENSE",
                "nemo/cfgs/C1D_PAPA/cpp_C1D_PAPA.fcm", "nemo/cfgs/C1D_PAPA/EXPREF/namelist_cfg",
                "nemo/cfgs/C1D_PAPA/EXPREF/iodef.xml", "nemo/arch/arch-linux_gfortran.fcm"):
        path = source / "private_runtime" / rel
        dest = stage / "upstream" / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        copy(path, dest)
    files = {str(p.relative_to(stage)): sha(p) for p in sorted(stage.rglob("*")) if p.is_file()}
    (stage / "MANIFEST.json").write_text(json.dumps({"schema": "ARCANA_R6_EVIDENCE_EXACT_SHA256_V1",
                  "files": files}, indent=2, sort_keys=True)+"\n")

if __name__ == "__main__":
    main(*(Path(value).resolve() for value in sys.argv[1:]))
