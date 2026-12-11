"""Verify the sealed R26 evidence and the exact scope of each certificate."""
import hashlib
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

    authority = read("native_contract.json")
    assert authority["ASPECT"]["ratified"] and authority["ExoPlaSim"]["ratified"]
    baseline = read("baseline.json")
    assert baseline["native_invocations"] == {"ASPECT": 1, "ExoPlaSim": 4, "NEMO": 0}
    assert [baseline[f"R25_{kind}"]["files"] for kind in ("FAIR", "GitHub")] == [77, 14]
    aspect = read("aspect_cert.json")
    assert aspect["verdict"] == "PASS_R26_MANUFACTURED_UNIFORM_NO_DATUM_ONLY"
    assert max(aspect[key]["aggregate"] for key in ("pre_datum_original", "final_original")) <= 1e-6
    assert aspect["surface_normalized_historical"] == "FAIL" and not aspect["AMR_MPI_restart_admitted"]
    assert aspect["R22_trace_and_mechanical_replay"]["screen_pass"]
    exo = read("exo_attribution.json")
    assert exo["control_equivalence"] == "PASS" and exo["attribution"] == "INITIALIZATION_SURFINI_REPLACES_PRESSURE_MEMORY"
    assert exo["first_comparable_fields_over_gate"] == ["spm"] and exo["first_resumed_initializer_change"] == "after_surfini"
    assert exo["original_split_pre_write_memory"] == "UNOBSERVED" and exo["historical_segmented"] == "FAIL"
    assert exo["whole_system_budgets"] == "UNBOUNDED" and exo["annual_scientific_equivalence"] == "UNQUALIFIED"
    gsw = read("gsw_scope.json")
    assert gsw["verdict"] == "PASS_R26_REFERENCE_COMPOSITION_PROPERTY_SCOPE_ONLY"
    assert len(gsw["properties"]) == 60 and len(gsw["hydrostatic_strip"]) == 6
    energy = read("energy.json")
    assert hashlib.sha256((root / "gsw_scope.json").read_bytes()).hexdigest() == energy["scope_certificate_sha256"]
    assert energy["parent_counts"] == [6, 12, 48, 36]
    assert len(energy["rows"]) == 18 and sum(r["ocean_status"] ==
               "PASS_R26_CONDITIONAL_LIQUID_STOCK_DATUM" for r in energy["rows"]) == 6
    assert all(r["combined_total_energy_J"] is None and not r["admitted"] for r in energy["rows"])
    assert energy["joint_energy_admission"] == "BLOCKED" and energy["canonical_state_selected"] is None
    nemo = read("nemo_runtime.json")
    assert nemo["verdict"] == "PASS_RECOVERED_R21_NEMO_XIOS_BINARY_IDENTITY"
    assert nemo["native_invocations"] == 0 and nemo["historical_salinity_pass"] == "PASS_RECONSTRUCTED_SP_ONLY"
    assert read("history.json")["state_at"] == "PASS"
    histories = read("native_history.json")
    assert histories["ASPECT"]["history_id"] != histories["ExoPlaSim"]["history_id"]
    for product in ("ASPECT", "ExoPlaSim"):
        value = histories[product]
        assert value["query"] == "PASS" and not value["canonical"] and not value["refinement_admitted"]
        assert set(value["lineage"]) == {value["raw_state_id"], value["derived_state_id"]}
    assert read("regression_summary.json")["total_passed"] == 156
    for result in read("resource_summary.json").values():
        assert not result["remaining"] and not result["timeout"] and result["resource_abort"] is None
    if (root / "aspect_native").exists():
        for product in ("ASPECT", "ExoPlaSim"):
            for name, pin in histories[product]["raw_files"].items():
                with (root / name).open("rb") as stream:
                    assert hashlib.file_digest(stream, "sha256").hexdigest() == pin
    print(f"R26_RESTORE_PASS {inventory['files']} files; ASPECT PASS; ExoPlaSim INITIALIZATION; six new conditional GSW roots")


if __name__ == "__main__":
    audit(Path(sys.argv[1]).resolve())
