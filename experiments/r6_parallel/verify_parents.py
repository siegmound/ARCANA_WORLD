"""Recheck sealed evidence and immutable authorities after the campaign."""
from setup import Path, HERE, save
from base import ROOT, CON, parent, sha
import json
import subprocess
import sys

sys.path.insert(0,str(HERE.parent/"r6_thermo_provider_pilot_v1"))
from arcana_g47_archive import verify

if __name__=="__main__":
    baseline=json.loads((HERE.parent/"r6_r3"/"receipt.json").read_text())
    current=verify(ROOT)
    if current!=baseline["manifest"]:
        raise ValueError("R3_PARENT")
    outputs=[current]
    for key,h in CON["parents"].items():
        path=ROOT.parent/key
        if sha(path/"MANIFEST.json")!=h:
            raise ValueError("PARENT_MANIFEST")
        outputs.append(verify(path))
    workspace=ROOT.parents[2]
    canon=list(workspace.glob("ARCANA_UNIVERSE_CANON_v0_3_73*.zip"))
    digest="58ce3ccdef7a1e395877446948b5e4a06c1316bc1b5a79e9af679b66448778fd"
    if not any(sha(path)==digest for path in canon):
        raise ValueError("CANON_DIGEST")
    source=workspace/"ARCANA_WORLD_R6_C11A_VERIFY.a7voPe"
    def git(*args):
        return subprocess.check_output(["git","-C",str(source),*args],text=True).strip()
    if git("rev-parse","HEAD")!="901cbb4a38916190df6a881bb561b6558dd997dd" or git("status","--porcelain"):
        raise ValueError("SOURCE_LOCK")
    save(Path(sys.argv[1]),{"parents":outputs,"canon_sha256":digest,"SOURCE_clean":True})
