"""Reopen the restored R17 evidence and check experimental publication."""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from arcana_worldsim.r6.identity import content_hash, thaw_json
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.store import HistoryStore


def read(path):
    return json.loads(path.read_text())


def verify(root):
    evidence = read(root / "audit.json")
    assert evidence["g49_E"]["activation"] == "INACTIVE_NO_SUBSEQUENT_AUTHORIAL_RATIFICATION"
    assert evidence["g49_E"]["S5"] == {"verdict": "FAIL", "threshold": 1e-10}
    assert evidence["solver"]["verdict"] == "PASS_SAMPLED_ACTION_ONLY"
    assert evidence["solver"]["metrics"]["iterations"] == 0
    assert len(evidence["solver"]["mode_inverse_action"]) == 6 and len(evidence["solver"]["references"]) == 3
    assert not evidence["solver"]["MINRES_solve"] and not evidence["solver"]["supervised"]["remaining"]
    assert len(evidence["climate"]["anchors"]) == 12
    assert not any(anchor["eligible"] for anchor in evidence["climate"]["anchors"])
    assert evidence["climate"]["production_runs"] == evidence["thermo"]["equilibria"] == evidence["physical_advances"] == 0
    assert evidence["thermo"]["comparison_errors"] == "UNBOUNDED" and len(evidence["thermo"]["Chen"]) == 4
    assert evidence["surface_ocean_contracts"]["ocean_thermal_provider"]["inversions"] == 0

    directory = root / "provider_runs"
    run = read(directory / "result.json")
    store = HistoryStore(directory / "history")
    query = HistoryQueryService(store)
    assert run["cache"]["cache_hit"] and run["cache"]["state_id"] == run["climate"]["state_id"]
    assert len(run["variations"]) == 6 and all(not row["cache_hit"] for row in run["variations"].values())
    assert len(run["negatives"]) == 7 and sum("conflict" in row for row in run["concurrent"]) == 1
    for name in ("timeout", "pss_limit"):
        supervised = read(directory / name / "RUN_EXIT.json")
        assert supervised["cleanup"]["signals"] and not supervised["remaining"]
    with store.read_view() as view:
        assert view.view_id == run["final_view"]
        assert len(view.records["states"]) == len(view.records["provenance"]) == 14
        for key, path in (("route", "routing"), ("climate", "climate")):
            item = run[key]
            state = store.read_state(item["state_id"])
            record = store.read_provenance(item["provenance_id"])
            raw = (directory / path / "result.json").read_bytes()
            assert record["attributes"]["raw_sha256"] == hashlib.sha256(raw).hexdigest()
            assert record["attributes"]["payload_sha256"] == content_hash(thaw_json(state.value["variables"]))
            assert state.applicability["canonical"] is False
            if key == "route":
                assert len(query.lineage(item["state_id"])["state_lineage"]) == 2
                assert state.applicability["mask"][-1] == "UNKNOWN"
                routed = json.loads(raw)
                assert routed["initial_paths"]["12"] == [12]
                assert routed["resolved_paths"]["12"][-1] == 22
                assert routed["next_raster_node"][-1] is None
            else:
                assert abs(json.loads(raw)["co2_ppm"][0] - 269.86360214649324) < 1e-10
    plan = run["query_and_plan"]
    assert plan["exact_retrieval"]["terrain"]["status"] == "CONFLICT"
    assert not plan["applicable_checkpoints"] and not plan["causal_cone"]["scientific_execution"]
    assert plan["request_status"] == "BLOCKED_NO_QUALIFIED_CHECKPOINT"
    return {"g49_E": "INACTIVE", "biome4_eligible_anchors": 0, "experimental_states": 14,
            "refinement": plan["request_status"], "physical_advances": 0}


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1])), sort_keys=True))
