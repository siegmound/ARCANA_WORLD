"""Verify an exact R24 evidence archive and the scoped scientific verdicts."""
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

    a = read("aspect_mode.json")
    assert a["surface_normalized_historical"] == "FAIL"
    assert a["pre_normalization_original_residual"] < a["external_threshold"] < a["post_normalization_original_residual"]
    assert a["prediction_error_over_frozen_rhs"] < 1e-12
    assert a["quad_by_order"]["3"]["mapped_divergence_defect"]["free_l2"] > 1e-2
    assert a["quad_by_order"]["7"]["mapped_divergence_defect"]["free_l2"] < 1e-11
    n = read("nemo_semantics.json")
    assert n["physical_salt_mass"] == "UNQUALIFIED" and n["R23_SP_verdict_retained"] == "PASS_RECONSTRUCTED_SP_ONLY"
    e = read("exo_lifecycle.json")
    assert e["native_runs"] == e["archived_in_memory_phase_pairs"] == 0 and e["serialized_split_staging_byte_identical"]
    assert e["scientific_equivalence"] == "FAIL_HISTORICAL_SEGMENTED" and e["complete_budgets"] == "UNBOUNDED"
    t = read("t0_capacity.json")
    assert t["selected"] is None and not t["canonical_materialization"] and t["T0_R_D"] == "CLOSED_1_OF_8"
    assert len(t["accounting_witnesses"]) == 12 and len(t["factorial_descriptors"]) == 48
    for row in t["accounting_witnesses"]:
        assert row["atmosphere"]["verdict"] == "FAIL_CONDITIONAL_PROFILE_CAPACITY"
        assert row["liquid_and_ice"]["status"] == "PASS_CONDITIONAL_LIQUID_STOCK_DATUM"
    p = read("exchange_preflight.json")
    assert p["status"] == "PASS_R22_MANUFACTURED_PREFLIGHT" and len(p["rejections"]) == 6
    assert p["derived_state_id"] not in p["raw_state_ids"] and p["raw_time"] != p["derived_time"]
    assert "156 passed" in (root / "regression_retry/STDOUT.txt").read_text()
    assert all(not json.loads(path.read_text())["remaining"] for path in root.glob("*/RUN_EXIT.json"))
    print(f"R24_RESTORE_PASS {inventory['files']} files; ASPECT post-datum FAIL; "
          "atmospheric capacity 12 FAIL; liquid datum 12 conditional PASS; six preflight rejections")


if __name__ == "__main__":
    audit(Path(sys.argv[1]).resolve())
