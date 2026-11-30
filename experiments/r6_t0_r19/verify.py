"""Verify restored R19 result claims against sealed reports and the retained store."""
import json
import math
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"src"))
from arcana_worldsim.r6.identity import content_hash,thaw_json
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.store import HistoryStore


def read(path):
    return json.loads(path.read_text())


def verify(root):
    pre=read(root/"preflight.json")
    runs=pre["mpi"]["runs"]
    assert {(x["cells"],x["rank"]) for x in runs}=={(c,r) for c in (62,496) for r in (1,2,4,8)}
    assert len(runs)==8 and sum(x["reused_R18"] for x in runs)==1
    assert sum(x["verdict"]=="PASS_BOUNDED_FGMRES" for x in runs)==7
    failure,=[x for x in runs if x["verdict"]=="FAIL_POSTFLIGHT"]
    assert (failure["cells"],failure["rank"])==(496,1)
    assert set(failure["failed_clauses"])=={"same_operator_Q2","same_operator_velocity_joint"}
    assert all(v>1e-10 for v in failure["failed_clauses"].values())
    assert all(row["residual"]<1e-10 and not row["live_processes"] for row in runs)
    assert pre["aspect"]["status"]=="NATIVE_GATE_CLOSED"
    t0=read(root/"T0_final.json")
    assert t0["T0_R_D"]=={"verified":1,"required":8,"closed":True}
    assert t0["CANON_R_G_SCOPE"]=="PASS" and t0["physical_admissions"]==0
    assert len(t0["cases"])==6
    for case in t0["cases"]:
        assert not case["joint_T0_element_and_parent_stock_pass"]
        assert case["global_budget"]["U"]["relative_gap"]>.034
        assert case["global_budget"]["Th"]["relative_gap"]>.010
    report=read(root/"beyer_coupon.json")
    assert report["source"]=="10.6084/m9.figshare.12293345.v3"
    assert 0<report["transfer_bytes"]<32*1024**2 and not report["full_file_retrieved"]
    assert report["months"]==list(range(1,13))
    assert all(all(values) for values in report["masks"].values())
    assert all(math.isclose(a+b,100,rel_tol=0,abs_tol=1e-12)
               for a,b in zip(report["values"]["cloudiness"],report["sunshine_percent_possible"],strict=True))
    assert pre["biome"]["eligible_anchors"]==0 and pre["biome"]["production_runs"]==0
    assert pre["thermo"]["M01"]==0 and pre["thermo"]["comparisons"]=="UNBOUNDED"
    gsw=read(root/"gsw_conversion.json")
    assert len(gsw["samples"])==18 and gsw["GSW_inversions"]==0 and not gsw["GDH1_reapplied"]
    for row in gsw["samples"]:
        assert row["sea_pressure_dbar"]==(row["absolute_Pa"]-101325)/10000
        assert abs(row["in_situ_C"]-row["reconstructed_in_situ_C"])<1e-10

    folder=root/"refinement_final"
    refinement=read(folder/"result.json")
    store=HistoryStore(folder/"history")
    item=refinement["state"]
    row=store.read_state(item["state_id"])
    path=HistoryQueryService(store).lineage(item["state_id"])
    assert item["state_id"]!=refinement["original_state_id"] and path["state_lineage"][1]["state_id"]==refinement["original_state_id"]
    assert refinement["unknown_children"]==4 and refinement["child_count"]==12
    assert sum(row.applicability["mask"][i]=="UNKNOWN" for i in range(12))==4
    assert content_hash(thaw_json(row.value)["variables"])==item["payload_sha256"]
    assert not refinement["physical_trajectory"] and not row.applicability["canonical"]
    return {"FGMRES_new_pass":6,"FGMRES_new_fail":1,"infeasible_frozen_joint_stocks":6,
            "Beyer_months":12,"Fastscapelib_children":12,"physical_advances":0}


if __name__=="__main__":
    print(json.dumps(verify(Path(sys.argv[1])),sort_keys=True))
