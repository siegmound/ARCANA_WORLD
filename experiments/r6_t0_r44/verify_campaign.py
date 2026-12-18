"""Independently verify admitted R44 states, lineage and final restart replay."""
from pathlib import Path
import argparse
import time
import hashlib
import numpy as np
from run_r41 import read,write,MODES,YEAR,restore,HistoryStore,HistoryQueryService,ACCEPT
from arcana_worldsim.r6.identity import thaw_json
from run_r44 import unpack,postflight,signed_faces,validate_reports,execute_trials
from replay_msrs import bits_state
from endpoint_projection import ProjectedCentennial
from restart_writer import RestartWriter
from provider_r44 import HistoricalProvider,HistoricalRequest
from guard_audit import paths,CHECKPOINT
from arcana_g47_archive import sha
from causal_archive import json_bytes

def main(root,contract_path,audit_path,out,skip_replay=False):
    started=time.monotonic()
    r=read(root/"result.json");c=read(contract_path);a=read(audit_path)
    assert r["status"]!="RUNNING"
    assert r["history_id"]==c["history_id"] and r["branch_id"]==c["branch_id"]
    assert len(r["accepted"])==len(r["checkpoints"])==r["new_physical_times"]
    assert len(r["checkpoints"])>0
    store=HistoryStore(root/"history")
    cps={str(x.checkpoint_id):x for x in store.checkpoints()}
    assert len(cps)==105+len(r["checkpoints"])
    r42,_=paths("R42","R6_T0_P1R42_20261218_NEW01","r42-fair.tar.zst")
    r41,_=paths("R41","R6_T0_P1R41_20261218_NEW01","r41-fair.tar.zst")
    r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    r43,_=paths("R43S","R6_T0_P1R43S_20261218_NEW01","r43s-fair.tar.zst")
    old40=read(r40/"physical_campaign/result.json")
    old41=read(r41/"campaign/result.json")
    old42=read(r42/"campaign/result.json")
    prev=None
    for row in old40["checkpoints"]+old41["checkpoints"]+old42["checkpoints"]:
        cp=cps[row["checkpoint"]]
        assert cp.parent_checkpoint_id==prev and float(cp.time_key)==row["clock_s"]
        q=HistoryQueryService(store).state_at(history_id=r["history_id"],branch_id=r["branch_id"],domain="global_geodynamics_restart",time_key=cp.time_key)
        assert str(q.state.state_id)==str(cp.restart_state_ids[0])
        prev=row["checkpoint"]
    assert prev==CHECKPOINT
    writer=RestartWriter(root/"archive",readonly=True);checked=0;raw_bytes=0
    for row,report in zip(r["checkpoints"],r["accepted"]):
        cp=cps[row["checkpoint"]]
        assert str(cp.parent_checkpoint_id)==prev and float(cp.time_key)==row["clock_s"]==report["clock_s"]
        q=HistoryQueryService(store).state_at(history_id=r["history_id"],branch_id=r["branch_id"],domain="global_geodynamics_restart",time_key=cp.time_key)
        assert str(q.state.state_id)==str(cp.restart_state_ids[0])
        marker=writer.committed(row["checkpoint"])
        assert marker["manifests"]==row["manifests"]==thaw_json(cp.restart_compatibility)["payloads_sha256"]
        for mode in MODES:
            err=report["local_error"][mode]
            assert err["geometry_area_relative"]<=ACCEPT["geometry_area"] and err["stress_increment_relative"]<=ACCEPT["stress_increment"] and err["displacement_increment_relative"]<=ACCEPT["displacement_increment"]
            validate_reports([report["whole"][mode],*report["branches"][mode]])
            key=row["manifests"][mode]
            for name in writer.archive.manifest(key):
                v=writer.query(row["checkpoint"],mode,name)
                raw_bytes+=v.nbytes
            checked+=1
        prev=row["checkpoint"]
        if checked%30==0:print("VERIFIED_BRANCHES",checked,flush=True)
    assert prev==r["final_checkpoint"]
    scheduled=c["P09"]["current_events"]+[x for x in c["P09"]["known_future_reference_crossings"] if x["clock_s"]<=r["clock_s"]+c["clock_representational_tolerance_s"]]
    assert {(x["boundary_id"],x["threshold_m"]) for x in r["events"]}=={(x["boundary_id"],x["threshold_m"]) for x in scheduled}
    assert all(not x["physical_event"] for x in r["events"])
    assert not any(writer.archive.recovery_inventory().values())
    last=r["checkpoints"][-1]
    previous=cps[last["checkpoint"]].parent_checkpoint_id
    before={k:unpack(writer,previous,k) for k in MODES}
    actual={k:unpack(writer,last["checkpoint"],k) for k in MODES}
    model=ProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    orientation=np.sign(signed_faces(model.m.columns.radial,model.m.faces))
    final_report=r["accepted"][-1]
    edge_faces={x["boundary_id"]:x["face_ids"] for x in a["edge_rows"]}
    affected={x["boundary_id"]:edge_faces[x["boundary_id"]] for x in final_report["events"]}
    independent={}
    for mode,factor in MODES.items():
        ref=old40["checkpoints"][0]["payloads"][mode]
        initial=restore(r40/"physical_campaign/payloads"/ref["file"],ref["sha256"])
        independent[mode]=postflight(model,initial,before[mode],actual[mode],factor,affected,orientation)
    replay={}
    if not skip_replay:
        rows=execute_trials(model,before,r42/"return_kernel.so",final_report["dt_s"],only_half=True)
        for (mode,tag),state,report,error,elapsed in rows:
            assert error is None and bits_state(state)==bits_state(actual[mode]),(mode,error)
            replay[mode]={"numeric_bits_exact":True,"wall_s":elapsed}
    writer.close()
    provider=HistoricalProvider(root/"archive",r43/"causal_archive")
    try:
        queries=[]
        for k in MODES:
            req=HistoricalRequest(r["history_id"],r["branch_id"],k,r["clock_s"],"u",(0,1,100))
            result=provider.query(req)
            assert result["checkpoint"]==r["final_checkpoint"] and np.array_equal(result["values"],actual[k]["u"].ravel()[[0,1,100]])
            missing=provider.query(HistoricalRequest(r["history_id"],r["branch_id"],k,r["clock_s"]+1.,"u"))
            assert missing["authority"]=="UNKNOWN" and missing["preceding_anchor"]["checkpoint"]==r["final_checkpoint"]
            queries.append(k)
    finally:provider.close()
    write(out,{"verdict":"PASS_R44_ADMITTED_HISTORY_REPLAY" if replay else "PASS_R44_ADMITTED_HISTORY_ARCHIVE","clock_s":r["clock_s"],"checkpoint":r["final_checkpoint"],"inherited_checkpoints":105,"inherited_histories":44,"verified_new_branch_states":checked,"verified_raw_bytes":raw_bytes,"events":"PASS_ALL_RECORDED_CROSSINGS","query_modes":queries,"independent_postflight":independent,"replay":replay,"elapsed_s":time.monotonic()-started})
    print("R44_HISTORY_VERIFIED",checked,r["clock_s"]/YEAR,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("contract",type=Path);p.add_argument("audit",type=Path);p.add_argument("out",type=Path);p.add_argument("--skip-replay",action="store_true")
    x=p.parse_args();main(x.root,x.contract,x.audit,x.out,x.skip_replay)
