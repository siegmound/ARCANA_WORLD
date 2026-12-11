"""Verify adjudication, manifests and restored RAW-FIRST history evidence offline."""
import json
from pathlib import Path
import sys

from native_history import verify_store
from nemo_column import digest


def verify(root, fair=False):
    def read(name):
        return json.loads((root / (name + ".json")).read_text())

    manifest = read("MANIFEST")
    actual = {str(f.relative_to(root)): digest(f) for f in root.rglob("*")
              if f.is_file() and f != root / "MANIFEST.json"}
    assert actual == manifest["files"]
    a, e, n, t, d, h = map(read, ("aspect", "exo", "nemo", "energy", "deep", "history"))
    assert a["verdict"] == "PASS_R27_UNIFORM_Q5_WITH_Q7_REFERENCE"
    assert a["historical_surface_normalization"] == "FAIL"
    assert set(a["comparator"]) == {"5", "7"}
    assert all(c[p]["aggregate"] < 1e-6 for c in a["comparator"].values()
               for p in ("residual_pre", "residual_final"))
    assert (e["run_count"], e["instrumentation"], e["segmented"], e["first_remaining_matched_phase"]) == (
        6, "PASS", "FAIL", "after_diabatic")
    assert all(p["exact"] for p in e["corrected_pressure_memory"].values())
    assert n["verdict"] == "PASS_R27_CONTRACT_A_VOLUME_TRACER_ONLY"
    assert n["ABI"]["loader_abi"] == "PASS" and len(n["arms"]) == 3
    assert all(row["pass"] and all(value <= n["prelaunch"]["gates"][key]
        for key, value in row["max_absolute_residuals"].items()) for row in n["arms"].values())
    assert n["P3"].startswith("BLOCKED") and n["contract_B"].startswith("BLOCKED")
    assert t["static_total"] == "BLOCKED" and len(t["rows"]) == 18
    assert all(r["total_energy_J"] is None and r["executed_transfer_kg"] == 0 for r in t["rows"])
    assert d["core_Fe_Ni_Si"]["observed_solidus_GPa"] == 150 and d["new_equilibrium_runs"] == 0
    assert d["dry_ferropericlase"]["near_center_measured_PVT_row"] is None
    assert d["hydrous_KLB_1"]["run_specific_modal_phase_fractions"] is None
    rows = h["branches"]
    assert set(rows) == {"ASPECT", "Exo_continuous", "Exo_split", "Exo_resumed", "Exo_corrected", "NEMO"}
    assert len({row["branch_id"] for row in rows.values()}) == 6 and not h["canonical"]
    assert rows["Exo_resumed"]["parent_states"] == [rows["Exo_split"]["raw_state_id"]]
    assert len(read("common_support")["rejections"]) == 6
    assert read("regression_summary")["total_passed"] == 156
    assert read("baseline")["T0_R_D"] == "CLOSED_1_OF_8"
    if fair:
        verify_store(root / "history-store", rows)
        for row in rows.values():
            assert all(digest(root/name) == sha for name, sha in row["raw_files"].items())
        assert digest(root/"deep_sources/SMS.zip") == d["core_Fe_Ni_Si"]["SMS_zip_SHA256"]
        assert digest(root/"iapws/iapws-1.5.4.tar.gz") == t["provider"]["IAPWS95_source_sha256"]
    return {"scope": "FAIR" if fair else "reviewed GitHub extract", "inventory": len(actual),
            "manifest_sha256": digest(root/"MANIFEST.json"), "scientific_verification": "PASS",
            "raw_history_queries_replayed": fair}


if __name__ == "__main__":
    print(json.dumps(verify(Path(sys.argv[1]), "--fair" in sys.argv[2:]), indent=2))
