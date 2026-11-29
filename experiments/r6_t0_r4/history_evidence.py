"""Catalog new qualification evidence without assigning canonical time or geometry."""
from context import Executor,Path,save,HERE
from history import Coordinator,prepare
from base import sha
import json
import sys


def run(root):
    parent=json.loads((HERE.parent/"r6_parallel"/"receipt.json").read_text())["manifest"]
    baseline=root.parent/parent["root"]/"MANIFEST.json"
    if sha(baseline)!=parent["manifest_sha256"]:
        raise ValueError("BASELINE_MANIFEST")
    groups={
      "mantle":["mantle/domain.json","mantle/cross_sections.json","fixed_inventory_gate.json"],
      "iron":["sources/iron.json","iron_phase_order.json"],
      "G48":[str(f.relative_to(root)) for f in sorted((root/"g48").glob("*.json"))],
      "thermal":["thermal_fixture.json","ADJUDICATION.json"],
    }
    store=Coordinator(root/"history")
    key=parent["manifest_sha256"]
    records=[(key,root,dict(files={},parents=[],metadata_only=True,epoch=None))]
    for name,files in groups.items():
        records.append((name,root,dict(files={f:{"sha":sha(root/f)} for f in files},parents=[key],
                                       canonical_epoch=None,domain="T0_qualification_no_time",
                                       time=None,bbox=None,semantics="stored_exact",
                                       physical_resolution=None)))
    with Executor(prepare,4,256) as ex:
        count=store.ingest(ex,records,"zlib6")
    for name,files in groups.items():
        dest=root/"history_restored"/name
        store.restore(name,dest)
        if not all(sha(dest/f)==sha(root/f) for f in files):
            raise ValueError("CATALOG_RESTORE")
    clean=store.db.execute("PRAGMA integrity_check").fetchone()[0]
    if clean!="ok" or store.query("WORLD_HISTORY",0,[-90,90,-180,180])["semantics"]!="missing_resolution":
        raise ValueError("CATALOG_ADMISSION")
    store.db.close()
    save(root/"history_receipt.json",dict(groups=groups,hash_parent=key,chunk_references=count,
          catalog_integrity=clean,restored_exact=True,WORLD_HISTORY_query="missing_resolution",
          canonical_epochs=0,physical_resolution_gain=None))


if __name__=="__main__":
    run(Path(sys.argv[1]).resolve())
