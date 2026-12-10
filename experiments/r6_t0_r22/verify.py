"""Verify a freshly unpacked R22 bundle and the experiment's checkpoint."""
import json
from pathlib import Path
import sys
from arcana_worldsim.r6.store import HistoryStore
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r20"))
from launch_exo import sha

def main(root):
    def read(rel):return json.loads((root/rel).read_text())
    actual={str(f.relative_to(root)):sha(f) for f in root.rglob("*")
            if f.is_file() and f!=root/"MANIFEST.json"}
    if actual!=read("MANIFEST.json")["files"]:
        raise ValueError("R22 bundle checksum")
    auth=read("authority.json")
    assert len(auth["cases"])==6 and not auth["physical_authorized"] and auth["selected_case"] is None
    operator=read("aspect_uniform_audit.json")
    assert operator["native_assembler_registration"] and not operator["uniform_PASS"]
    assert operator["operator_relative"]<1e-10 and read("aspect_trace_audit.json")["trace_algebra_pass"]
    assert read("exo_probe/report.json")["parity"]=="FAIL"
    assert not read("nemo_ledger.json")["PASS"]
    design=read("t0_review.json")
    assert len(design["alternatives"])==2 and all(len(a["element_stock_witnesses"])==6 for a in design["alternatives"])
    fixture=read("exchange/report.json")
    store=HistoryStore(root/"exchange/history")
    checkpoint=store.read_checkpoint(fixture["checkpoint"])
    assert checkpoint["checkpoint_id"]==fixture["checkpoint"]
    for field in fixture["ledgers"]["atmosphere"]["values"]:
        assert sum(d["values"][field][0] for d in fixture["ledgers"].values())==0
    assert all(not json.loads(p.read_text())["remaining"] for p in root.glob("**/RUN_EXIT.json"))
    print(f"R22_RESTORE_PASS {len(actual)} files and manufactured exchange checkpoint")

if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
