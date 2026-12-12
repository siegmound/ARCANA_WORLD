"""Bind the immutable R29 parent archives and scoped R30 authority."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

CODE=Path(__file__).resolve().parent
REPO=CODE.parents[1]
PARENT=REPO.parent/"ARCANA_R6_T0_R29_DELIVERY_NEW01"
DELIVERY=REPO.parent/"ARCANA_R6_T0_R30_DELIVERY_NEW01"
WORK=DELIVERY/"work"
PARENT_ROOT="R6_T0_P1R29_20261212_NEW01"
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
    receipt=read(CODE.parent/"r6_t0_r29/receipt.json")
    assert receipt["fresh_remote_Git_LFS"]["initial_object_cache_empty"]
    assert receipt["scientific_commit"]==parent["scientific_commit"] and receipt["post_publication_regressions"]["passed"]==156
    archives={}
    for name,root in (("fair",FAIR),("github",PUBLIC)):
        inventory=verify(root)
        archive=PARENT/f"r29-{name}.tar.zst"
        details=[inventory["manifest_sha256"],sha(archive),inventory["files"],inventory["bytes"],archive.stat().st_size]
        assert details==parent[name]
        archives[name]=inventory|{"archive_sha256":details[1],"archive_bytes":details[-1]}
    traces={"initial_LFS_checkout_failed_pointer_retained":sha(PARENT/"github-remote-first-clone/r29.tar.zst"),
            "fresh_clone_empty_cache":sha(PARENT/"github-remote-initial-cache.txt"),
            "successful_inventory":sha(PARENT/"github-remote-inventory.json")}
    return {"R29":parent,"archives":archives,"contract_sha256":sha(CONTRACT),
            "R29_restore_operational_records":traces,"R29_history_count":26,
            "CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","M01":0,"WORLD_HISTORY_advances":0}


if __name__=="__main__":
    write(Path(sys.argv[1]),verify_baseline())
