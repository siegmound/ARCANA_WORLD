"""Verify scientific dispositions and query the restored experimental archive."""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from arcana_worldsim.r6.identity import content_hash, thaw_json
from arcana_worldsim.r6.state import AuthorityClass
from arcana_worldsim.r6.store import HistoryStore


def load(path):
    return json.loads(path.read_text())


def verify(root):
    pin = load(Path(__file__).with_name("contract.json"))
    certificate = load(root / "certificate.json")
    assert certificate["equivalence_review_status"] == "PASS_EVIDENCE_ONLY"
    assert certificate["historical_S5"] == {"verdict": "FAIL", "threshold": 1e-10}
    assert not certificate["active"] and not certificate["scalability_qualified"]
    assert set(certificate["meshes"]) == {"62", "496"}
    for mesh in certificate["meshes"].values():
        assert set(mesh["coverage"]) == {"16", "20", "24"}
        assert [row["rank"] for row in mesh["ranks"]] == [1, 2, 4, 8]
        for rank in mesh["ranks"]:
            for group in ("field", "same_operator_coefficients", "invariants"):
                assert all(clause["verdict"] == "PASS" for clause in rank[group].values())
            assert rank["rank_operator_identity"] == "PASS"
            assert rank["same_operator_residual"]["verdict"] == "PASS"
    probe = load(root / "backend/bounded_exact.probe.json")
    solve = load(root / "backend/bounded_exact.solve.json")
    budget = pin["solver"]
    assert probe["iterations"] == 0
    for row in (probe, solve):
        assert row["positivity_min_sample"] > 0
        assert row["symmetry"] <= budget["symmetry"] and row["linearity"] <= budget["linearity"]
        assert row["probe_and_solve_s"] < budget["seconds"]
    assert solve["iterations"] == budget["iterations"] and solve["reason"] < 0
    assert solve["relative_original_residual"] > budget["residual"]
    coarse = load(root / "coarse.json")
    assert coarse["six_mode_intermediate"]["nonpositive_diagonals"] == 69
    assert min(coarse["three_mode_interpolation"]["coarse"]["energy_relative"][3:]) > .9

    binding_root = root / "bindings_final"
    receipt = load(binding_root / "receipt.json")
    store = HistoryStore(binding_root / "history")
    paths = dict(source="source", alias="alias", invalidated="invalidated", gsw="gsw", flexure="flex")
    with store.read_view() as view:
        assert receipt["final_view"] == view.view_id
        for label, relative in paths.items():
            item = receipt[label]
            state = store.read_state(item["state_id"])
            provenance = store.read_provenance(item["provenance_id"])["attributes"]
            assert state.authority_class == AuthorityClass.FIXTURE_ONLY
            assert state.applicability["canonical"] is False
            assert provenance["payload_sha256"] == content_hash(thaw_json(state.value["variables"]))
            raw = (binding_root / relative / "result.json").read_bytes()
            assert hashlib.sha256(raw).hexdigest() == provenance["raw_sha256"]
            assert content_hash(provenance["binding"]) == item["cache_key"]
        flex = store.read_state(receipt["flexure"]["state_id"])
        assert flex.parent_state_ids == (receipt["source"]["state_id"],)
    assert len({receipt[key]["state_id"] for key in paths}) == 5
    assert receipt["cache"]["cache_hit"] and receipt["cache"]["state_id"] == receipt["source"]["state_id"]
    assert len(receipt["negative"]) == 11 and len(receipt["R15_negative"]) == 4

    ocean = load(binding_root / "gsw/result.json")
    assert not ocean["physical_admission"] and not ocean["GDH1_load_applied_again"]
    lo, hi = ocean["shoreline_open_m"]
    assert len(ocean["cases"]) == 6
    for row in ocean["cases"]:
        for gravity in ("spherical", "constant_g_same_spherical_volume"):
            case = row[gravity]
            assert case["verdict"] == "PASS_CANDIDATE" and lo < case["sea_level_m"] < hi
            assert max(map(abs, case["residual"].values())) < pin["ocean"]["maximum_residual"]
    surface = load(binding_root / "flex/result.json")
    assert abs(surface["load_relative_residual"]) < 1e-12
    assert surface["deflection_m"][-1] is None and surface["mask"][-1] == "UNKNOWN"
    assert all(surface["routing"][key] is None for key in ("discharge", "storage", "precipitation"))
    thermo = load(root / "thermo.json")
    assert thermo["minimized_points"] == 0 and not thermo["transfer_to_ARCANA"]
    assert len(thermo["Chen"]) == 4
    assert all("UNBOUNDED" in status for status in thermo["blocked"].values())
    return {"G49_E_clauses": "PASS_EVIDENCE_ONLY", "MUMPS_GAMG": "FAIL_RESIDUAL",
            "provider_states": 5, "ocean_dossiers": 6, "hydrous_observations": 4, "M01": 0}


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1])), sort_keys=True))
