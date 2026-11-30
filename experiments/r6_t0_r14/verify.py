"""Verify scientific status and replay selected diagnostics on restored R14 evidence."""
import json
import math
from pathlib import Path
import sys

from hierarchy import certify
from exchange import verify_fixtures

HERE=Path(__file__).resolve().parent


def load(p):
    return json.loads(p.read_text())


def verify(root):
    a=load(root/"g49_audit_final.json")
    g=a["G49_R7"]
    assert g["probe"]["iterations"]==0 and g["probe"]["positivity_min_sample"]>0
    assert g["solve"]["iterations"]==650 and g["solve"]["reason"]<0
    assert 1e-10<g["independent_original_residual"]<1e-5
    assert all(v["bitwise_same_frozen_serialization"] for v in a["operators"].values())
    assert all(v["historical_S5_velocity_error"]>1e-10 for v in a["archived_R13_reference_states"].values())
    assert g["staged_pressure_and_rational"]=="NOT_RUN_RESIDUAL_GATE" and not a["proposal_active"]
    assert not any(root.glob("g49_retry/bounded_pressure*")) and not any(root.glob("g49_retry/bounded_rational*"))
    assert "different pre and post smoothers" in (root/"g49/bounded_exact.probe.log").read_text()
    computed=certify(root/"g49_certificate")
    archived=load(root/"hierarchy.json")
    for old,new in zip(archived["levels"],computed["levels"],strict=True):
        assert all(math.isclose(v,new[k],rel_tol=1e-12,abs_tol=1e-20) for k,v in old.items())
    q=load(root/"isotope.json")
    assert len(q["candidates"])==6 and not q["admitted"]
    for case in q["candidates"]:
        assert case["T0_joint_element_and_parent_balance"]=="PASS_CANDIDATE"
        assert math.isclose(sum(case["owner_mass_kg"].values()),q["total_mass_kg"],rel_tol=1e-10)
        for owner in case["owners"].values():
            assert all(v["stock_kg"] is None for v in owner["native_T0_daughters"].values())
        assert max(v for owner in case["owners"].values() for v in owner["R13_excess_preserved_kg"].values())>0
    thermal=load(root/"thermal.json")
    assert thermal["retained_41955"]=="PRE declared local storage" and thermal["physical_time_advanced_s"]==0
    assert all(not row["candidate_storage_matches_PRE"] for row in thermal["results"])
    fixture=verify_fixtures(HERE.parents[1])
    assert fixture==load(root/"exchange_final.json")
    assert not fixture["BIOME4_executions"] and not fixture["WORLD_HISTORY_writes"]
    print("R14_VERIFIED",len(q["candidates"]),len(fixture["contracts"]),len(computed["levels"]))


if __name__=="__main__":
    verify(Path(sys.argv[1]))
