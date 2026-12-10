"""Stage R22 evidence without intermediate build objects or duplicate runtimes."""
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r20"))
from launch_exo import sha
from stage_evidence import copy

def main(source,stage):
    stage.mkdir(parents=True)
    for p in sorted(source.rglob("*")):
        rel=p.relative_to(source)
        if not p.is_file() or "__pycache__" in rel.parts or p.name.startswith("core."):
            continue
        if rel.parts[0].endswith("_inputs") and p.suffix==".so":
            continue
        if rel.parts[0]!="aspect_uniform_NEW03" and p.suffix==".so" and not p.name.startswith("libarcana_r22_native"):
            continue
        if "build" in rel.parts and not (p.name in {"CMakeCache.txt","link.txt","flags.make"} or p.suffix==".so"):
            continue
        dst=stage/rel
        dst.parent.mkdir(parents=True,exist_ok=True)
        copy(p,dst)
    for p in HERE.rglob("*"):
        if not p.is_file() or p.name=="receipt.json" or "__pycache__" in p.parts:
            continue
        dst=stage/"code_snapshot"/p.relative_to(HERE)
        dst.parent.mkdir(parents=True,exist_ok=True)
        copy(p,dst)
    files={str(f.relative_to(stage)):sha(f) for f in sorted(stage.rglob("*")) if f.is_file()}
    (stage/"MANIFEST.json").write_text(json.dumps({"schema":"ARCANA_R6_EVIDENCE_EXACT_SHA256_V1","files":files},
                    indent=2,sort_keys=True)+"\n")

if __name__=="__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
