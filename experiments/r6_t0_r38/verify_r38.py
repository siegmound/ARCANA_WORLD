"""Audit the retained R38 continuation without additional physical integration."""
from collections import Counter
import math
from pathlib import Path
import sys
import numpy as np
from preflight import read, write, sha, baseline, accepted_states, ACCEPT, T2
from continue_region import fixture
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.identity import thaw_json
from r38_adaptive import Adaptive, decode
from arcana_worldsim.r6.query import HistoryQueryService
from verify_r33 import history

def audit(root):
    pin = baseline()
    accepted_states(pin)
    contract = read(root / "extension_contract.json")
    result = read(root / "continuation_result.json")
    assert result["baseline_checkpoint"] == T2
    assert result["continuous_vs_restart_exact"]
    assert read(root / "attempt_01/continuation_result.json")["continuous_vs_restart_exact"]
    assert len(result["accepted"]) == result["accepted_steps"] <= 256
    assert len(result["rejected"]) == result["rejected_steps"] <= 32
    assert result["elapsed_wall_s"] <= 600
    clock = 13.33649737934052
    previous = T2
    peaks = Counter()
    thermal = 0.
    store = HistoryStore(root / "history")
    checkpoints = {str(c.checkpoint_id):c for c in store.checkpoints()}
    for row in result["accepted"]:
        clock += row["dt_s"]
        assert math.isclose(clock, row["clock_s"], abs_tol=1e-12)
        cp = checkpoints[row["checkpoint"]]
        restart = store.read_state(cp.restart_state_ids[0])
        payload = thaw_json(restart.value)
        assert cp.parent_checkpoint_id == previous
        assert payload["ledger"] == {k:v for k,v in row.items() if k != "checkpoint"}
        assert payload["cumulative"] == row["cumulative"]
        assert payload["main"]["state"]["clock_s"] == row["clock_s"]
        snapshot = store.read_state(cp.retained_history_state_ids[0])
        assert snapshot.time_support.time_key == cp.time_key
        assert snapshot.history_id == contract["baseline"]["history_id"]
        assert snapshot.branch_id == contract["baseline"]["branch_id"]
        assert snapshot.domain == "regional_geology"
        assert restart.parent_state_ids == snapshot.parent_state_ids
        previous = row["checkpoint"]
        for key in ("local_error","cumulative_refinement"):
            assert row[key]["geometry"] <= ACCEPT["geometry_halving"]
            assert row[key]["state_increment"] <= ACCEPT["stress_increment_halving"]
            peaks[key+"_geometry"] = max(peaks[key+"_geometry"], row[key]["geometry"])
        cum = row["cumulative"]
        assert cum["geometry_lte"] <= ACCEPT["geometry_halving"]
        assert cum["state_lte"] <= ACCEPT["stress_increment_halving"]
        assert max(cum["bound"],cum["upper_actual"]) <= ACCEPT["stress_uncertainty"]
        for arm in ("nominal_steps","upper_steps","refined_steps"):
            for report in row[arm]:
                assert report["independent_midpoint_constitutive"] <= ACCEPT["constitutive"]
                assert report["inertia_scale"] <= ACCEPT["quasistatic_error"]
                assert report["rigid_projection_power_fraction"] <= ACCEPT["quasistatic_error"]
                assert report["max_strength_fraction"] < 1
                assert max(v for k,v in report["parent_properties"].items() if k.endswith("drift")) <= ACCEPT["parameter_drift"]
                e=report["parent_energy"]
                assert e["thermal_relative"] <= ACCEPT["energy"]
                assert max(e["parent_central_ownership_relative"].values()) <= ACCEPT["energy"]
                assert abs(e["heat_change_J"]-e["creep_heat_J"]-e["external_thermal_J"]-e["radiogenic_J"]) <= ACCEPT["energy"]*max(abs(e["heat_change_J"]),abs(e["external_thermal_J"]),1)
                m=report["R37_mechanical"]
                for key in ("force_relative","torque_relative"):
                    assert m[key] <= ACCEPT["equilibrium"]
                for key in ("parent_energy_relative","central_energy_relative"):
                    assert m[key] <= ACCEPT["energy"]
                if arm=="nominal_steps": thermal += e["heat_change_J"]
    assert previous == result["last_checkpoint"] and math.isclose(clock,result["clock_s"],abs_tol=1e-12)
    query = HistoryQueryService(store).state_at(history_id=contract["baseline"]["history_id"],branch_id=contract["baseline"]["branch_id"],
        domain="regional_geology",time_key=cp.time_key)
    assert str(query.state.state_id) == cp.retained_history_state_ids[0]
    assert payload["main"] == read(root/"last_state.json")
    assert len(list(store.checkpoints())) == 3+len(result["accepted"])
    model=Adaptive(root)
    final=decode(payload["main"])
    props=model.properties(final)
    with np.load(root/"parent_T2.npz") as initial:
        heat_change = float(np.sum(final["parent"]["heat_J"]-initial["heat_J"]))
        assert abs(heat_change-thermal) <= ACCEPT["energy"]*max(abs(thermal),1)
    # Thermal posting and final anomaly remain in the full parent owner.
    report={"verdict":"PASS_RETAINED_R38_CHECKPOINT","history":history(),"checkpoint":previous,
        "clock_s":clock,"checkpoint_count":3+len(result["accepted"]),"query_and_lineage":"PASS",
        "accepted":len(result["accepted"]),"rejected":len(result["rejected"]),
        "rejection_reasons":dict(Counter(x["reason"] for x in result["rejected"])),
        "geometry_peaks":dict(peaks),"parent_thermal_postings_J":thermal,
        "parent_final_heat_J":float(np.sum(final["parent"]["heat_J"])),
        "final_properties":props["diagnostics"],"fixture":fixture(),
        "continuous_vs_restart_exact":True,"cumulative":result["cumulative"],
        "ladder":result["ladder"],"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8",
        "WORLD_HISTORY_advances":0,"M01":0}
    return report

if __name__=="__main__":
    write(Path(sys.argv[2]),audit(Path(sys.argv[1])))
