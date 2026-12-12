"""Verify retained R28 bytes in-place, without another expanded parent archive."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PARENT = REPO.parent / "ARCANA_R6_T0_R28_DELIVERY_NEW01"
R27 = REPO.parent / "ARCANA_R6_T0_R27_DELIVERY_NEW01"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")


def audit():
    sys.path.insert(0,str(HERE.parent/"r6_thermo_provider_pilot_v1"))
    from arcana_g47_archive import verify
    contract=read(HERE/"contract.json")
    for path,key in ((REPO,"scientific_parent"),(PARENT/"github-remote-fresh","evidence_parent")):
        actual=subprocess.check_output(["git","-C",path,"rev-parse","HEAD"],text=True).strip()
        assert actual==contract[key]
    archives={}
    for name in ("fair","github"):
        directory=PARENT/("fair-fresh-restore" if name=="fair" else "github-remote-restore")/"R6_T0_P1R28_20261211_NEW01"
        got=verify(directory)
        digest=sha(PARENT/f"r28-{name}.tar.zst")
        assert [got["manifest_sha256"],digest,got["files"],got["bytes"]]==contract[f"archive_{name}"]
        archives[name]=got|{"archive_sha256":digest}
    return {"archives":archives,"contract_sha256":sha(HERE/"contract.json"),
            "scientific_parent":contract["scientific_parent"],"evidence_parent":contract["evidence_parent"],
            "R28_authority":contract["R28_authority"],"R29_authority":contract["R29_authority"],
            "CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","M01":0,"WORLD_HISTORY_advances":0}


if __name__=="__main__":
    write(Path(sys.argv[1]),audit())
