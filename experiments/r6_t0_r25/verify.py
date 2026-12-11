"""Verify the exact R25 archive and the scoped conclusions."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_thermo_provider_pilot_v1"))
from arcana_g47_archive import verify


def audit(root):
    inventory = verify(root)

    def read(name):
        return json.loads((root / name).read_text())

    authority = read("authority_and_baseline.json")
    contract = read("contract.json")
    assert authority["scientific_parent"] == contract["scientific_parent"]
    assert authority["evidence_parent"] == contract["evidence_parent"]
    assert authority["native_runs"] == {"ASPECT": 0, "ExoPlaSim": 0, "NEMO Ocean": 0}
    assert authority["retained"] == {
        "ASPECT_surface_normalized": "FAIL", "ExoPlaSim_segmented": "FAIL",
        "ExoPlaSim_budgets": "UNBOUNDED", "NEMO_SP": "PASS_RECONSTRUCTED_SP_ONLY",
        "NEMO_R21_R22": "FAIL", "CANON_R_G_SCOPE": "PASS", "T0_R_D": "CLOSED_1_OF_8",
    }
    for kind in ("fair", "github"):
        assert authority[f"R24_{kind}"] == contract[f"R24_{kind}"]
    t0 = read("feasibility_v2.json")
    assert t0["selected"] is None and not t0["canonical_materialization"]
    assert t0["parent_counts"] == [6, 12, 48] and t0["native_integrations"] == 0
    assert len({r["candidate_id"] for r in t0["candidates"]}) == len(t0["candidates"]) == 36
    results = Counter((r["version"], r["path"], r["ocean"]["status"]) for r in t0["candidates"])
    assert results == {
        ("v1", "A", "BLOCKED_GSW_INHERITED_PRESSURE_ENVELOPE"): 6,
        ("v1", "A", "PASS_CONDITIONAL_LIQUID_STOCK_DATUM"): 6,
        ("v1", "B", "BLOCKED_AIR_ADMISSION_NO_JOINT_DATUM"): 12,
        ("v2", "B", "PASS_CONDITIONAL_LIQUID_STOCK_DATUM"): 6,
        ("v2", "B", "BLOCKED_AIR_ADMISSION_NO_JOINT_DATUM"): 6,
    }
    for row in t0["candidates"]:
        assert row["joint_verdict"] == "BLOCKED_PHYSICAL_ADMISSION"
        assert row["ice_geography_displacement_load"] is None and row["boundary_energy_J"] is None
        if row["air"] == "PASS_CONDITIONAL_PRESSURE_RH_VAPOR":
            assert abs(row["vapor_relative_error"]) <= 1e-8
            assert abs(row["water_stock_relative_error"]) <= 1e-8
            assert row["executed_transfer_kg"] == 0 and row["unresolved_physical_condensate_kg"] is None
        ocean = row["ocean"]
        if ocean["status"] == "PASS_CONDITIONAL_LIQUID_STOCK_DATUM":
            lo, hi = ocean["shoreline_open_interval_m"]
            assert lo < ocean["solution"]["sea_level_m"] < hi
            assert max(map(abs, ocean["relative_stock_errors"])) <= 1e-8
    nemo = read("nemo_preflight.json")
    assert nemo["native_invocations"] == 0 and nemo["old_salt_failures"] == ["R21", "R22"]
    assert nemo["old_verdict"] == "PASS_RECONSTRUCTED_SP_ONLY"
    assert nemo["physical_salt_mass"] == "BLOCKED_NO_INDEPENDENT_PROGNOSTIC_WATER_AND_SPECIES_MASSES"
    assert nemo["archived_PAPA_fields"]["sn"]["dtype"] == "float64"
    history = read("history.json")
    assert len(history["rejections"]) == 6 and history["derived_state_id"] not in history["raw_state_ids"]
    assert history["raw_time"] != history["derived_time"]
    assert read("regression_summary.json")["total_passed"] == 156
    for result in read("resource_summary.json").values():
        assert not result["remaining"] and not result["timeout"] and result["resource_abort"] is None
    print(f"R25_RESTORE_PASS {inventory['files']} files; 12 conditional air-liquid results; 156 scoped tests")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    audit(parser.parse_args().root.resolve())
