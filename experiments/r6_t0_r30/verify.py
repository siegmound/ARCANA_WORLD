"""Verify a freshly restored R30 evidence bundle and scientific boundaries."""
from collections import Counter
import json
from pathlib import Path
import sys

from identity import CODE, read, sha
from history_r30 import verify_history

sys.path.insert(0,str(CODE.parent/"r6_thermo_provider_pilot_v1"))
from arcana_g47_archive import verify as exact_inventory

PUBLIC_MEMBERS={
    "baseline.json","authority.json","adaptive.json","coupon.json","temporal_annual.json","temporal_semiannual.json",
    "budgets.json","mom6.json","climate.json","properties.json","requirements.json","consumers.json","history.json",
    "common_support.json","resources.json","regression.json","documentation/contract.json",
    "documentation/admission.md","science_source_sha256.json","PUBLICATION_SCOPE.md"
}


def verify(root,fair):
    inventory=exact_inventory(root)
    if not fair:
        assert set(read(root/"MANIFEST.json")["files"])==PUBLIC_MEMBERS
    def named(name):
        return read(root/f"{name}.json")
    a=named("adaptive")
    assert a["verdict"].startswith("R29_AMR_FAIL") and a["MPI_ranks_2_4_8"]=="BLOCKED_SERIAL_PREDECESSOR"
    assert max(a["constant_FE_mode"].values())<1e-12
    assert a["projected_integration_attribution"]["independent_subface_vs_native_full_interior_l2"]<1e-10
    assert named("coupon")["verdict"]=="PASS_EXACT_MANUFACTURED_TRANSFER"
    annual,semi=(named(f"temporal_{name}") for name in ("annual","semiannual"))
    assert annual["verdict"]=="PASS_ANNUAL_TESTED_BOUNDARY"
    assert "verdict" in semi
    assert named("mom6")["verdict"].startswith("BLOCKED")
    assert named("climate")["horizontal"]["verdict"]=="PASS_STATIC_CONSERVATIVE_INTERSECTION"
    assert named("climate")["geographic_diagnostics_run"]==0
    assert named("budgets")["verdict"]["energy"].endswith("GLOBAL_UNBOUNDED")
    assert named("properties")["energy"]["complete_static_energy"] is None
    gate=named("requirements")
    assert Counter(row["status"] for row in gate["requirements"].values())=={"PASS":1,"PARTIAL":5,"BLOCKED":2}
    assert gate["T0_R_D"]=="CLOSED_1_OF_8" and gate["canonical_T0"] is None
    for name,digest in gate["R30_report_SHA256"].items():
        assert sha(root/f"{name}.json")==digest
    assert named("regression")["total_passed"]==156 and len(named("common_support")["rejections"])==6
    h=named("history")
    assert sum(len(row["identities"]) for row in h["inherited"].values())==26
    assert h["refinement_anchors"]==h["WORLD_HISTORY_advances"]==h["M01"]==0
    if fair:
        verify_history(root,h)
    return inventory|{"scientific_verification":"PASS","raw_history_queries_replayed":fair,"R30_histories":len(h["branches"])}


if __name__=="__main__":
    print(json.dumps(verify(Path(sys.argv[1]),"--fair" in sys.argv[2:]),indent=2))
