"""Bind the immutable R30 parent archives and scoped R31 authority."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

CODE=Path(__file__).resolve().parent
REPO=CODE.parents[1]
PARENT=REPO.parent/"ARCANA_R6_T0_R30_DELIVERY_NEW01"
DELIVERY=REPO.parent/"ARCANA_R6_T0_R31_DELIVERY_NEW01"
WORK=DELIVERY/"work"
PARENT_ROOT="R6_T0_P1R30_20261212_NEW01"
FAIR=PARENT/"fair-fresh-restore"/PARENT_ROOT
PUBLIC=PARENT/"github-remote-restore"/PARENT_ROOT
CONTRACT=CODE/"contract.json"


def read(path):
    return json.loads(path.read_text())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def write(path, data):
    with path.open("x") as stream:
        json.dump(data,stream,indent=2,allow_nan=False)
        stream.write("\n")


def git(path,*args):
    return subprocess.check_output(["git","-C",str(path),*args],text=True).strip()


def require(work, package):
    authority=read(work/"authority.json")
    assert authority["contract_sha256"]==sha(CONTRACT) and package in authority["ratified"]
    assert read(work/"baseline.json")["contract_sha256"]==sha(CONTRACT)
    return read(CONTRACT)


def verify_baseline():
    sys.path.insert(0,str(CODE.parent/"r6_thermo_provider_pilot_v1"))
    from arcana_g47_archive import verify
    contract=read(CONTRACT)
    parent=contract["parent"]
    assert git(REPO,"rev-parse","HEAD")==parent["scientific_head"]
    assert git(REPO,"rev-parse","HEAD^")==parent["scientific_commit"]
    assert git(PARENT/"github-remote-fresh","rev-parse","HEAD")==parent["evidence_commit"]
    receipt=read(CODE.parent/"r6_t0_r30/receipt.json")
    assert receipt["fresh_remote_Git_LFS"]["initial_object_cache_empty"]
    assert receipt["scientific_commit"]==parent["scientific_commit"] and receipt["scoped_regressions"]["after_FAIR_restore"]==156
    archives={}
    for name,root in (("fair",FAIR),("github",PUBLIC)):
        inventory=verify(root)
        archive=PARENT/f"r30-{name}.tar.zst"
        details=[inventory["manifest_sha256"],sha(archive),inventory["files"],inventory["bytes"],archive.stat().st_size]
        assert details==parent[name]
        archives[name]=inventory|{"archive_sha256":details[1],"archive_bytes":details[-1]}
    refs=dict(line.split()[::-1] for line in (PARENT/"verified-final-remote-refs.txt").read_text().splitlines())
    assert refs["refs/heads/r6/g36r2-fair-repair-20261127"]==parent["scientific_head"]
    assert refs["refs/heads/evidence/r6-t0-p1r30-20261212-new01"]==parent["evidence_commit"]
    assert receipt["local_custody_and_replay"]["scientific_reports_recomputed"]==11
    return {"R30":parent,"archives":archives,"contract_sha256":sha(CONTRACT),
            "initial_R30_LFS_cache_empty":True,"R30_history_count":38,
            "CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","M01":0,"WORLD_HISTORY_advances":0}



if __name__=="__main__":
    write(Path(sys.argv[1]),verify_baseline())
