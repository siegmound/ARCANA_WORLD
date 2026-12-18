"""Independent R39 evidence audit, with no additional physical evolution."""
from pathlib import Path
import math
import sys
import numpy as np
from preflight import read,write,sha,ACCEPT
from arcana_g47_archive import verify
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.identity import thaw_json
from verify_r33 import history
from recovery import DiagnosticAdaptive,decode

def audit(root,parent):
    receipt=read(Path(__file__).resolve().parents[1]/"r6_t0_r38/receipt.json")
    assert receipt["remote_publication"]=="PASS" and receipt["scientific_commit"]=="1ba66cceb9704e164d8cf3ae0fb77e3295595608"
    assert receipt["evidence_commit"]=="05189abf8029ccf59f0c68d6414f3f40d84a2648"
    assert verify(parent)["manifest_sha256"]==receipt["archives"]["fair"]["manifest_sha256"]
    baseline=read(parent/"continuation_result.json")
    r=read(root/"regional_result.json")
    assert r["baseline_checkpoint"]==baseline["last_checkpoint"] and r["continuous_vs_restart_exact"]
    assert r["status"]=="PASS_R39_BOUNDED_EXTENSION" and len(r["accepted"])==1
    assert r["new_extension_s"]>0 and r["remaining_GPE_estimate_s"]<.0001
    assert r["upper_GPE_final"]<=ACCEPT["parameter_drift"]
    store=HistoryStore(root/"history")
    old=HistoryStore(parent/"history")
    checkpoints={str(c.checkpoint_id):c for c in store.checkpoints()}
    inherited={str(c.checkpoint_id):c for c in old.checkpoints()}
    assert len(checkpoints)==len(inherited)+1==12
    assert all(checkpoints[k].to_dict()==c.to_dict() for k,c in inherited.items())
    cp=checkpoints[r["last_checkpoint"]]
    assert cp.parent_checkpoint_id==baseline["last_checkpoint"]
    rest=store.read_state(cp.restart_state_ids[0]);payload=thaw_json(rest.value)
    assert payload["main"]==read(root/"last_state.json") and payload["cumulative"]==r["cumulative"]
    assert payload["ledger"]=={k:v for k,v in r["accepted"][0].items() if k!="checkpoint"}
    query=HistoryQueryService(store).state_at(history_id=cp.history_id,branch_id=cp.branch_id,domain="regional_geology",time_key=cp.time_key)
    assert str(query.state.state_id)==cp.retained_history_state_ids[0]
    row=r["accepted"][0]
    assert math.isclose(float(cp.time_key),baseline["clock_s"]+row["dt_s"],abs_tol=1e-12)
    for k in ("local_error","cumulative_refinement"):
        assert row[k]["geometry"]<=ACCEPT["geometry_halving"]
        assert row[k]["state_increment"]<=ACCEPT["stress_increment_halving"]
    assert r["cumulative"]["geometry_lte"]<=ACCEPT["geometry_halving"]
    assert r["cumulative"]["state_lte"]<=ACCEPT["stress_increment_halving"]
    assert max(r["cumulative"]["bound"],r["cumulative"]["upper_actual"])<=ACCEPT["stress_uncertainty"]
    assert r["cumulative"]["bound"]>=baseline["cumulative"]["bound"]
    assert r["cumulative"]["geometry_abs_error_m"]>=baseline["cumulative"]["geometry_abs_error_m"]
    for arm in ("nominal_steps","upper_steps","refined_steps"):
        for report in row[arm]:
            assert report["independent_midpoint_constitutive"]<=ACCEPT["constitutive"]
            assert report["inertia_scale"]<=ACCEPT["quasistatic_error"]
            assert report["max_strength_fraction"]<1
            assert report["rigid_projection_power_fraction"]<=ACCEPT["quasistatic_error"]
            assert max(report["parent_properties"][k] for k in ("P_relative_drift","log_rate_drift","modulus_alternative_drift","geometry_linearization_drift","normal_support_drift","forcing_drift"))<=ACCEPT["parameter_drift"]
            assert report["parent_energy"]["thermal_relative"]<=ACCEPT["energy"]
            assert max(report["parent_energy"]["parent_central_ownership_relative"].values())<=ACCEPT["energy"]
            for key in ("force_relative","torque_relative"):
                assert report["R37_mechanical"][key]<=ACCEPT["equilibrium"]
            for key in ("parent_energy_relative","central_energy_relative"):
                assert report["R37_mechanical"][key]<=ACCEPT["energy"]
    model=DiagnosticAdaptive(parent)
    upper=model.properties(decode(payload["upper"]))["diagnostics"]
    assert upper["forcing_drift"]==r["upper_GPE_final"]
    previous_payload=thaw_json(old.read_state(inherited[baseline["last_checkpoint"]].restart_state_ids[0]).value)
    heat_change=float(np.sum(np.array(payload["main"]["parent"]["heat_J"])-np.array(previous_payload["main"]["parent"]["heat_J"])))
    thermal_posted=sum(p["parent_energy"]["heat_change_J"] for p in row["nominal_steps"])
    assert abs(heat_change-thermal_posted)<=ACCEPT["energy"]*max(abs(thermal_posted),1)
    guard=read(root/"guard_trials.json")
    assert len(guard["trials"])==24
    violations=[e for trial in guard["trials"] for e in trial["evaluations"] if e["violations"]]
    assert violations and all(e["violations"]==["forcing_drift"] for e in violations)
    assert all(e["phase"].startswith("upper:") for e in violations)
    precision=read(root/"precision.json")
    assert len(precision)==6
    for a,b in zip(precision[:3],precision[3:]):
        assert a["status"]==b["status"] and a["evaluations"]==b["evaluations"]
    scaling=read(root/"scaling.json")
    assert len(scaling["rows"])==9
    full=scaling["rows"][-1]
    assert (full["triangles"],full["nodes"],full["dof"])==(128880,64442,128884)
    for b in scaling["rows"]:
        assert max(b["solution_error"],b["residual"])<1e-9 and b["reference_element_error"]<1e-11
        assert b["matrix_free_error"]<1e-11
    temporal=read(root/"temporal_scaling.json")
    assert len(temporal)==3
    for b in temporal:
        assert b["restart_exact"] and b["convergence_ratio"]>3.5 and b["midpoint_error"]<1e-4 and b["passive_mass_residual"]==0
    storage=read(root/"history_scaling.json")
    assert storage["HistoryStore"][-1]["checkpoints"]==128
    assert all(x["exact_restore"] for arm in storage["content_addressed"] for x in arm["rows"])
    projections=read(root/"projections.json")
    assert len(projections["projections"])==9 and projections["global_physics"]=="OPEN"
    assert all(x["FP64_gate_pass"] for x in projections["gpu"] if x["precision"]=="FP64")
    inherited_history=history()
    return {"verdict":"PASS_R39_SCOPED_EVIDENCE","regional_checkpoint":r["last_checkpoint"],"regional_clock_s":r["clock_s"],
        "checkpoint_count":12,"inherited_histories":inherited_history["inherited_histories"],"query_and_lineage":"PASS",
        "upper_GPE_final":upper["forcing_drift"],"parent_heat_change_J":heat_change,"parent_thermal_postings_J":thermal_posted,
        "guard_attribution":"upper branch GPE only","guard_violations":len(violations),"precision_55_85":"IDENTICAL",
        "spatial_cases":len(scaling["rows"]),"global_temporal_cases":len(temporal),"history_fixture_count":128,
        "global_physical_admission":False,"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","WORLD_HISTORY_advances":0,"M01":0}
if __name__=="__main__":
    write(Path(sys.argv[3]),audit(Path(sys.argv[1]),Path(sys.argv[2])))
