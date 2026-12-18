"""Reconcile the fully computed first accepted state after a missing argument."""
from pathlib import Path
import json
import sys
import hashlib
from arcana_worldsim.r6.identity import thaw_json
from arcana_worldsim.r6.store import HistoryStore
from run_r41 import read, write, MODES, YEAR, restore
from run_r44 import unpack, postflight, signed_faces, validate_reports
from endpoint_projection import ProjectedCentennial
from restart_writer import RestartWriter
from guard_audit import paths, CHECKPOINT
from causal_archive import json_bytes
from arcana_g47_archive import sha
import numpy as np

def main(work,contract_path,audit_path):
    c=read(contract_path);audit=read(audit_path)
    root=work/"guard-transfer"
    old=read(root/"result.json")
    assert old["final_checkpoint"]==CHECKPOINT and not old["accepted"]
    replay=read(root/"first_step_replay.json")
    assert replay["numeric_bits_exact"] and set(replay["branches"])==set(MODES)
    store=HistoryStore(root/"history")
    cp=max(store.checkpoints(),key=lambda x:float(x.time_key))
    assert str(cp.parent_checkpoint_id)==CHECKPOINT and len(store.checkpoints())==106
    state=store.read_state(cp.restart_state_ids[0]);v=thaw_json(state.value)
    report=v["report"];refs=v["payloads"];clock=float(cp.time_key)
    assert report["clock_s"]==clock and report["dt_s"]==replay["dt_s"]
    for mode in MODES:validate_reports([report["whole"][mode],*report["branches"][mode]])
    writer=RestartWriter(root/"archive")
    identity=(old["history_id"],old["branch_id"],clock)
    try:
        # Common commit was missing solely because the call omitted the store.
        # Validate all prepared bytes against manifest, then repeat postflight.
        writer.reconcile(identity,str(cp.checkpoint_id),CHECKPOINT,refs,store,{"kind":"ACCEPTED_PHYSICAL_STEP","report_sha256":hashlib.sha256(json_bytes(report)).hexdigest(),"events":report["events"],"recovered_from":"interrupted_result.json"})
        actual={k:unpack(writer,str(cp.checkpoint_id),k) for k in MODES}
        before={k:unpack(writer,CHECKPOINT,k) for k in MODES}
        r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
        model=ProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
        init=read(r40/"physical_campaign/result.json")["checkpoints"][0]["payloads"]
        edges={r["boundary_id"]:r["face_ids"] for r in audit["edge_rows"]}
        affected={v["boundary_id"]:edges[v["boundary_id"]] for v in report["events"]}
        orientation=np.sign(signed_faces(model.m.columns.radial,model.m.faces))
        post={}
        for k,factor in MODES.items():
            first=restore(r40/"physical_campaign/payloads"/init[k]["file"],init[k]["sha256"])
            post[k]=postflight(model,first,before[k],actual[k],factor,affected,orientation)
            assert post[k]==report["independent_postflight"][k]
        envelope=json.loads(writer.query(str(cp.checkpoint_id),"nominal","restart_envelope").tobytes())
        event_records=[dict(v,checkpoint=str(cp.checkpoint_id)) for v in report["events"]]
        old.update(status="RECOVERED_FIRST_ACCEPTED",clock_s=clock,final_checkpoint=str(cp.checkpoint_id),accepted=[report|{"checkpoint":str(cp.checkpoint_id)}],checkpoints=[{"checkpoint":str(cp.checkpoint_id),"clock_s":clock,"manifests":refs,"parent":CHECKPOINT}],events=old["events"]+event_records,next_guard_s=envelope["forcing"]["valid_until_s"],new_physical_times=1,elapsed_wall_s=238.38,uncertainty=report["uncertainty"])
        write(root/"result.json",old)
        write(work/"recovery_receipt.json",{"verdict":"PASS_RECONCILED_EXISTING_ACCEPTED_STATE","checkpoint":str(cp.checkpoint_id),"clock_s":clock,"physical_replay":replay,"independent_postflight":post,"original_contract_sha256":sha(contract_path),"no_recomputed_physical_trial":True,"prior_execution_wall_s":238.38})
        print("RECOVERED",clock/YEAR,str(cp.checkpoint_id),flush=True)
    finally:writer.close()

if __name__=="__main__":main(*map(Path,sys.argv[1:]))
