"""Actual zero-time guard restoration through the successor writer."""
import argparse
from pathlib import Path
import shutil
import time
import json
import numpy as np
from guard_audit import paths, receipt, CHECKPOINT
from run_r41 import read
from causal_archive import CausalArchive
from msrs import load_original
from chunks import flatten
from restart_writer import RestartWriter, MODES
from arcana_worldsim.r6.store import HistoryStore
from arcana_g47_archive import sha

def main(out, audit):
    if out.exists():
        raise FileExistsError(out)
    guard=read(audit)
    assert guard["checkpoint"]==CHECKPOINT
    r42,_=paths("R42","R6_T0_P1R42_20261218_NEW01","r42-fair.tar.zst")
    r43,_=paths("R43S","R6_T0_P1R43S_20261218_NEW01","r43s-fair.tar.zst")
    result=read(r42/"campaign/result.json")
    identity=(result["history_id"],result["branch_id"],result["clock_s"])
    last=result["checkpoints"][-1]
    parent=result["checkpoints"][-2]["checkpoint"]
    states={mode:load_original(r42/"campaign/chunks",last["payloads"][mode]["manifest"]) for mode in MODES}
    envelope={"mesh_sha256":guard["mesh_sha256"],"operator_sha256":read(r42/"campaign/contract.json")["operator_sha256"],"forcing":{"authority":"R42_EXPIRED_AT_GUARD","successor":None},"event_state":{"support":[{"boundary_id":row["boundary_id"],"latent_E_m":row["latent_E_m"],"actual_physical_rift_state":None} for row in guard["edge_rows"]],"threshold_interval_m":[5000,30000],"weakness":"UNKNOWN"},"controller":{"clock_s":result["clock_s"],"next_dt_s":None},"authority":"EXACT_PARENT_RESTORATION_NO_NEW_PHYSICAL_TIME"}
    out.mkdir()
    shutil.copytree(r42/"campaign/history",out/"history")
    store=HistoryStore(out/"history")
    writer=RestartWriter(out/"archive")
    started=time.monotonic()
    try:
        refs=writer.stage(identity,CHECKPOINT,parent,states,envelope)
        try:
            writer.query(CHECKPOINT,"nominal","u")
        except KeyError:
            pass
        else:
            raise AssertionError("unreconciled archive visible")
        # Raw original -> causal writer -> independently reopened query.
        report={"kind":"EXACT_PARENT_RESTORATION","source_manifests":{mode:last["payloads"][mode]["manifest"] for mode in MODES},"new_physical_times":0,"guard_audit_sha256":sha(audit)}
        writer.reconcile(identity,CHECKPOINT,parent,refs,store,report)
    finally:
        writer.close()
    reader=RestartWriter(out/"archive",readonly=True)
    raw_bytes=0
    try:
        for mode in MODES:
            for field,value in flatten(states[mode]):
                expected=np.asarray(value)
                actual=reader.query(CHECKPOINT,mode,field)
                assert actual.dtype==expected.dtype and actual.shape==expected.shape and actual.tobytes()==expected.tobytes()
                raw_bytes+=actual.nbytes
            assert json.loads(reader.query(CHECKPOINT,mode,"restart_envelope").tobytes())==envelope
        assert len(store.checkpoints())==105
        inventory=reader.archive.recovery_inventory()
        assert not any(inventory.values())
    finally:
        reader.close()
    result={"verdict":"PASS_ZERO_TIME_PARENT_TRANSFER","source_checkpoint":CHECKPOINT,"clock_s":identity[2],"manifest_references":refs,"raw_bytes_verified":raw_bytes,"history_checkpoint_count":105,"new_physical_times":0,"event_mutation":False,"elapsed_s":time.monotonic()-started,"recovery_inventory":inventory}
    (out/"transfer_result.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("out",type=Path);p.add_argument("audit",type=Path)
    a=p.parse_args();main(a.out,a.audit)
