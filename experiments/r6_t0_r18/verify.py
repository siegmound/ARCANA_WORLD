"""Verify retained evidence and resolve the restored experimental checkpoint."""
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"src"))
from arcana_worldsim.r6.checkpoint import CheckpointEnvelope
from arcana_worldsim.r6.replay import validate_replay_inputs
from arcana_worldsim.r6.store import HistoryStore
from activation import authorize, binding
from gravity import digest


def read(path):
    return json.loads(path.read_text())


def verify(root):
    r16=root/"parent_R16"
    authority=binding(r16)
    assert authority==read(root/"activation.json")
    solver=read(root/"solver/postflight.json")
    authorize(r16,cells=496,rank=4,orders=(16,20,24),operator_sha256=solver["operator_sha256"])
    assert authority["historical_S5"]["verdict"]=="FAIL"
    assert authority["separate_gates"]["ASPECT_native"]=="CLOSED"
    assert authority["separate_gates"]["T0_R_D_verified"]==1
    assert solver["verdict"]=="PASS_BOUNDED_FGMRES" and solver["MINRES_SPD"]=="UNPROVEN"
    assert solver["solver"]["iterations"]==548 and all(v["verdict"]=="PASS" for v in solver["metrics"].values())
    assert solver["metrics"]["residual_original"]["value"] < 1e-10
    assert len(solver["exact_pressure_rational"])==3
    supervised=read(root/"solver/RUN_EXIT.json")
    assert supervised["exit_code"]==0 and not supervised["remaining"]

    e=root/"checkpoint_final"
    trial=read(e/"result.json")
    holdout=HistoryStore(e/"history")
    cp=CheckpointEnvelope.from_dict(holdout.read_checkpoint(trial["checkpoint"]["checkpoint_id"]))
    assert trial["exact_recovery"] and cp.to_dict()==trial["checkpoint"]
    recipe=holdout.read_replay_recipe(trial["replay"]["recipe_id"])
    inputs=validate_replay_inputs(holdout,recipe)
    assert str(inputs.expected_state.state_id)==trial["replay"]["produced_state_id"]
    assert trial["replay"]["status"]=="VERIFIED"
    assert not trial["physical_restart"] and not trial["interpolation"] and not trial["integration"]
    assert len(trial["refinement"]["children"])==8 and trial["refinement"]["generated_child_states"]==0
    assert len(trial["negatives"])==3
    assert digest(e/"adapter_run/result.json")==trial["archived_output_sha256"]

    audit=read(root/"provider_audit.json")
    assert audit["climate"]["runtime"]["status"]=="REBUILT_PINNED_SOURCE_DISTINCT_FAIR_BINARY"
    assert audit["climate"]["runtime"]["test_execution_count"]==0
    assert audit["climate"]["anchor_count"]==12 and audit["climate"]["eligible_anchors"]==0
    assert sum(row["beyer_native_exact_time_coordinate"] for row in audit["climate"]["anchors"])==10
    assert audit["climate"]["Beyer"]["cloud"]["attrs"]["units"]=="percent"
    assert audit["climate"]["Beyer"]["bytes_fetched"] < 2*1024**2
    assert audit["climate"]["P7S"]["governed_0ka_profile_count"]==65
    assert audit["ocean"]["new_GSW_solves"]==0 and len(audit["ocean"]["frozen_cases"])==6
    assert audit["thermo"]["status"]=="UNBOUNDED" and audit["thermo"]["M01"]==0
    return dict(G49_E="ACTIVE_CERTIFIED_SCOPE",FGMRES=solver["verdict"],replay=trial["replay"]["status"],
                child_geometry=8,BIOME4_production_runs=0,physical_advances=0)


if __name__=="__main__":
    print(json.dumps(verify(Path(sys.argv[1])),sort_keys=True))
