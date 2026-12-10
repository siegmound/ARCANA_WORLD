"""Verify the sealed campaign and check that gate classifications survive restore."""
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

    cycles = read("aspect_cycles.json")["passes"]
    assert cycles[1]["matrix_delta_previous_nnz"] == 0
    assert cycles[1]["rhs_delta_previous_norm"] == 0
    assert not cycles[1]["exact_constant_gauge"]
    live = read("aspect_live_comparison.json")
    assert live["observed_control_reproduces_R22"]
    assert not live["post_datum_original_pass"]
    assert not live["tighter_authorized_by_contract"]
    assert live["cycles"][-1]["pre_datum_original"]["aggregate"] <= live["original_gate"]
    nemo = read("nemo_initial.json")
    assert nemo["budget_verdict"] == "PASS_RECONSTRUCTED_SP_ONLY"
    assert nemo["historical_R21"] == nemo["historical_R22"] == "FAIL"
    assert nemo["physical_salt_mass"] == "UNQUALIFIED"
    t0 = read("t0_check.json")
    assert len({(w["scenario"], w["dossier"]) for w in t0["witnesses"]}) == 12
    assert t0["selected"] is None and not t0["physical_authorized"]
    for folder in ("aspect_build", "aspect_native_control", "aspect_offline_NEW06", "nemo_offline", "t0_offline"):
        run = read(f"{folder}/RUN_EXIT.json")
        assert run["exit_code"] == 0 and not run["remaining"]
    assert all(not json.loads(p.read_text())["remaining"] for p in root.glob("**/RUN_EXIT.json"))
    assert "155 passed" in (root / "regression.log").read_text()
    print(f"R23_RESTORE_PASS {inventory['files']} files; ASPECT pre-datum PASS / post-datum FAIL; reconstructed SP PASS; 12 T0 witnesses")


if __name__ == "__main__":
    audit(Path(sys.argv[1]).resolve())
