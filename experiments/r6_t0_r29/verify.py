"""Verify extracted R29 inventories and their scoped claims."""
import json
from pathlib import Path
import sys

from baseline import HERE, read, sha
from history_r29 import verify_history

sys.path.insert(0,str(HERE.parent/"r6_thermo_provider_pilot_v1"))
from arcana_g47_archive import verify as inventory


def verify(root, fair):
    receipt=inventory(root)
    def report(name):
        return read(root/f"{name}.json")
    a=report("aspect_1")
    assert a["verdict"]=="FAIL_R29_ADAPTIVE_GATE" and a["owned_cells"]==187
    assert a["full_native_condensed_matrix_relative"]<1e-10
    assert a["interface"]["pairs"]==180
    e=report("exo_corrected")
    assert report("exo_attribution")["confirmed"] and e["verdict"]=="PASS_SHORT_WINDOW_ONLY"
    assert not e["failed_records"] and e["threshold"]==1e-10
    m=report("exo_mixed")
    assert m["verdict"]=="PASS_MIXED_NATIVE_ENDPOINT_AND_COLD_CONTROL_ONLY"
    assert m["wet_cells"]+m["dry_cells"]==2048
    assert report("mom6")["verdict"].endswith("PREFLIGHT_BLOCKED")
    energy=report("energy")
    assert energy["certified_static_total"] is None and len(energy["rows"])==18
    assert all(r["top_cap_gravitational_energy_bound_J"][0] <= r["top_cap_gravitational_energy_bound_J"][1]
               for r in energy["rows"])
    climate=report("climate")
    assert len(climate["conditional_candidate_support"])==18 and climate["executions"]==0
    assert report("deep")["core"]["new_cold_property"]["T_K"]==300
    g=report("t0_gate")
    for disposition,count in (("PASS",1),("PARTIAL",5),("BLOCKED",2)):
        assert sum(v["status"]==disposition for v in g["requirements"].values())==count
    for name,digest in g["evidence_sha256"].items():
        assert sha(root/f"{name}.json")==digest
    assert g["T0_R_D"]=="CLOSED_1_OF_8" and g["physical_endpoint_admission"]=="BLOCKED"
    assert len(report("common_support")["rejections"])==6
    assert report("regression_summary")["total_passed"]==156
    assert report("baseline")["R29_authority"]=="Tutte e tre, entro i limiti e i gate R29"
    h=report("history")
    assert len(h["branches"])==9 and sum(len(r["identities"]) for r in h["inherited"].values())==17
    assert h["refinement_anchors"]==h["WORLD_HISTORY_advances"]==h["M01"]==0
    if fair:
        verify_history(root,h)
    return receipt|{"scientific_verification":"PASS","raw_history_queries_replayed":fair}


if __name__=="__main__":
    print(json.dumps(verify(Path(sys.argv[1]),"--fair" in sys.argv[2:]),indent=2))
