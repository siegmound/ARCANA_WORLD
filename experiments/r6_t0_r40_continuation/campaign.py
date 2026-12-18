"""Autonomous R40 decadal regionalized-material global physical campaign."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib
import json
import math
import os
import resource
import signal
import sys
import time
import numpy as np
from secular import Secular,Rejected,compare,ACCEPT,YEAR
from global_initialization import SOURCE,read,sha
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.identity import HistoryId,BranchId
from arcana_worldsim.r6.checkpoint import CheckpointEnvelope
from arcana_worldsim.r6.state import AuthorityClass,SupportClass,TimeSupport,SpatialSupport,DomainStateEnvelope
from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.query import HistoryQueryService

MODES={"nominal":1.,"lower_viscosity":1/3,"upper_viscosity":3.}
STOP=False
def halt(sig,frame):
    global STOP
    STOP=True
def write(path,value):
    temp=path.with_suffix(path.suffix+".pending")
    temp.write_text(json.dumps(value,indent=2,allow_nan=False)+"\n")
    os.replace(temp,path)
def snapshot(path,state):
    partial=path.with_suffix(".pending")
    fields={k:v for k,v in state.items() if k!="geo"}
    for key,v in state["geo"].items():
        if key=="chemical":
            for i,component in enumerate(v):fields[f"geo_chemical_{i}"]=np.asarray(component)
        else:fields["geo_"+key]=np.asarray(v)
    with partial.open("wb") as stream:
        np.savez(stream,**fields)
        stream.flush();os.fsync(stream.fileno())
    os.replace(partial,path)
    return sha(path)
def restore(path,digest):
    assert sha(path)==digest
    with np.load(path,allow_pickle=False) as data:
        state={k:data[k] for k in data.files if not k.startswith("geo_")}
        state["geo"]={k[4:]:data[k] for k in data.files if k.startswith("geo_") and not k.startswith("geo_chemical_")}
        state["geo"]["chemical"]=tuple(data[f"geo_chemical_{i}"] for i in range(4))
    state["clock"]=float(state["clock"])
    return state

def equal(a,b):
    return all(np.array_equal(a[k],b[k]) for k in a if k!="geo") and all(np.array_equal(a["geo"][k],b["geo"][k]) for k in a["geo"] if k!="chemical") and all(np.array_equal(x,y) for x,y in zip(a["geo"]["chemical"],b["geo"]["chemical"],strict=True))
def memory():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024

def store_step(root,store,identity,states,report,previous):
    started=time.monotonic()
    index=report["index"]
    refs={}
    for mode,state in states.items():
        path=root/"payloads"/f"{index:05}_{mode}.npz"
        digest=snapshot(path,state)
        refs[mode]={"sha256":digest,"bytes":path.stat().st_size,"file":path.name}
    # External payloads are content-verified, and the queryable metadata
    # remains small and independent of the full quadrature stress arrays.
    oldcp,oldstate=previous
    provenance=ProvenanceRecord.create(activity="R40 global thermal-LAB authorial physical candidate",
        input_refs=() if oldstate is None else (str(oldstate.state_id),),
        source_refs=(identity["contract_sha256"],identity["source_geometry_sha256"],identity["initial_prestress_sha256"]),
        parent_provenance_ids=() if oldstate is None else oldstate.provenance_ids,attributes={"canonical":False})
    restart=DomainStateEnvelope.create(history_id=identity["history_id"],branch_id=identity["branch_id"],domain="global_geodynamics_restart",
        time_support=TimeSupport(str(states["nominal"]["clock"]),"physical_seconds_since_authorial_T0","SNAPSHOT"),
        spatial_support=SpatialSupport("SOURCE_global",(),"128880 triangles, 12 plate owners","GLOBAL"),
        authority_class=AuthorityClass.DERIVED_AUTHORITY,support_class=SupportClass.DERIVED_SUPPORTED,
        parent_state_ids=() if oldstate is None else (str(oldstate.state_id),),provenance_ids=(str(provenance.record_id),),
        payload_ref="sha256:"+refs["nominal"]["sha256"],value={"payloads":refs,"report":report},model_derived=True,
        applicability={"canonical":False,"authorial_regional_material_classes":"global phase-limited continuum candidate"})
    checkpoint=CheckpointEnvelope.create(history_id=identity["history_id"],branch_id=identity["branch_id"],time_key=restart.time_support.time_key,
        restart_state_ids=(str(restart.state_id),),retained_history_state_ids=(str(restart.state_id),),
        runtime_identity={"operator_sha256":identity["operator_sha256"]},configuration=identity,seed_lineage={},
        parent_checkpoint_id=None if oldcp is None else str(oldcp.checkpoint_id),restart_compatibility={"payloads_sha256":{k:v["sha256"] for k,v in refs.items()}})
    store.append_transaction((provenance,restart,checkpoint))
    reopened=HistoryStore(root/"history")
    query=HistoryQueryService(reopened).state_at(history_id=identity["history_id"],branch_id=identity["branch_id"],
        domain="global_geodynamics_restart",time_key=checkpoint.time_key)
    assert str(query.state.state_id)==str(restart.state_id)
    recovered={k:restore(root/"payloads"/v["file"],v["sha256"]) for k,v in refs.items()}
    for k in states:assert equal(states[k],recovered[k])
    info={"checkpoint":str(checkpoint.checkpoint_id),"payloads":refs,"checkpoint_wall_s":time.monotonic()-started,"restart_exact":True}
    return recovered,(checkpoint,restart),info

def step_twice(m,state,dt,mode):
    first,r1=m.step(state,dt/2,mode)
    last,r2=m.step(first,dt/2,mode)
    return last,[r1,r2]

def uncertainty(states):
    main=states["nominal"]
    result={}
    for label in ("lower_viscosity","upper_viscosity"):
        other=states[label]
        result[label]={"displacement_RMS_difference_m":float(np.linalg.norm(main["u"]-other["u"])/math.sqrt(len(main["u"]))),
            "max_displacement_difference_m":float(np.max(np.linalg.norm((main["u"]-other["u"]).reshape(-1,2),axis=1))),
            "stress_relative_L2":float(np.linalg.norm(main["stress"]-other["stress"])/max(np.linalg.norm(main["stress"]),1.)),
            "heat_difference_J":float(np.sum(other["heat"]-main["heat"])),
            "area_relative_max":float(np.max(abs(other["geo"]["face"]/main["geo"]["face"]-1)))}
    return result

def run(root,work):
    root.mkdir();(root/"payloads").mkdir()
    resource.setrlimit(resource.RLIMIT_AS,(32*2**30,32*2**30))
    signal.signal(signal.SIGTERM,halt);signal.signal(signal.SIGINT,halt)
    pilot=read(work/"pilot_midpoint/pilot_result.json")[-1]
    assert pilot["status"]=="NUMERICAL_PILOT_PASS"
    phase=work/"phase_reference";prestress=work/"prestress_volume16"
    model=Secular(phase,prestress)
    event=read(SOURCE/"R6_T0_EVENT_ELIGIBILITY_CENSUS_V3.json")
    expiry=min(float(r["earliest_modeled_initiation_elapsed_years"]) for r in event["candidates"] if r["earliest_modeled_initiation_elapsed_years"] is not None)
    assert expiry>10
    contract={"scope":"R40 global authorial thermal-LAB Maxwell-plastic geodynamic continuum","source_geometry_sha256":model.m.columns.mesh.normalized_sha256,
        "initial_prestress_sha256":sha(prestress/"prestress.npz"),"phase_reference_sha256":sha(phase/"phase_reference.json"),
        "pilot_sha256":sha(work/"pilot_midpoint/pilot_result.json"),"material_contract":read(work/"pilot_midpoint/launch_contract.json"),
        "operator_sha256":sha(Path(__file__).with_name("secular.py")),"acceptance":ACCEPT,"mode_viscosity_factors":MODES,
        "target_years":[1,10],"year_s":YEAR,"SOURCE_forcing_event_horizon_years":expiry,"maximum_dt_s":YEAR,
        "initial_dt_s":.5*YEAR,"wall_limit_s":13800,"aggregate_RAM_limit_bytes":400_000_000_000,"disk_limit_bytes":400_000_000_000,
        "integration":"step doubling implicit midpoint with per-arm phase, energy, mass, equilibrium and local return gates; execute lower/upper viscosity branches",
        "scope_limit":"continuous diffuse source plate owner, effective decadal rheology and hydrostatic open compensation reservoir; no explicit subduction or fault jump within this contract",
        "physical_uncertainty":"three authorial effective-viscosity branches; track entire trajectory, separate from phase-LAB structural alternatives and canonical history",
        "canonical":False,"M01":False}
    write(root/"contract.json",contract)
    identity={"history_id":str(HistoryId.from_payload({"model":"R40_SOURCE_thermal_LAB_maxwell_plastic","contract":sha(root/"contract.json")})),
        "contract_sha256":sha(root/"contract.json"),"source_geometry_sha256":contract["source_geometry_sha256"],
        "initial_prestress_sha256":contract["initial_prestress_sha256"],"operator_sha256":contract["operator_sha256"]}
    identity["branch_id"]=str(BranchId.from_payload(identity))
    write(root/"identity.json",identity)
    initial=model.initial();states={k:initial for k in MODES}
    store=HistoryStore(root/"history")
    t0=time.monotonic()
    states,previous,checkpoint=store_step(root,store,identity,states,{"index":0,"clock_s":0.,"status":"QUALIFIED_INITIAL_REFERENCE"},(None,None))
    accepted=[];rejected=[];records=[checkpoint|{"clock_s":0.,"index":0}]
    dt=contract["initial_dt_s"];stop="TEN_YEARS_COMPLETE"
    targets=[YEAR,10*YEAR]
    write(root/"progress.json",{"clock_s":0.,"accepted":accepted,"rejected":rejected,"checkpoints":records,"status":"RUNNING"})
    # No thermal/constitutive recalibration is performed during step trials.
    # The independent branches use the same physical time and distinct
    # explicitly bounded viscosity and basal relaxation assumptions.
    with ThreadPoolExecutor(max_workers=4) as pool:
        for target in targets:
            while states["nominal"]["clock"]<target-1e-5:
                clock=states["nominal"]["clock"]
                if STOP or time.monotonic()-t0>13300:
                    stop="RESOURCE_OR_TIME_STOP";break
                if dt<YEAR/4096:
                    stop="MINIMUM_NUMERICAL_STEP";break
                h=min(dt,target-clock,contract["maximum_dt_s"])
                started=time.monotonic()
                # Whole nominal step and its refined two-step alternative
                # start from the same real checkpoint; uncertainty branches
                # continue their own retained checkpoints.
                jobs={"whole":pool.submit(model.step,states["nominal"],h,1.)}
                jobs.update({k:pool.submit(step_twice,model,states[k],h,mode) for k,mode in MODES.items()})
                trial={};errors={}
                for k,job in jobs.items():
                    try:trial[k]=job.result()
                    except Exception as exc:errors[k]=str(exc)
                if errors:
                    rejected.append({"clock_s":clock,"dt_s":h,"reasons":errors,"wall_s":time.monotonic()-started})
                    dt=h/2
                else:
                    error=compare(states["nominal"],trial["whole"][0],trial["nominal"][0])
                    checks=error["geometry_area_relative"]<=ACCEPT["geometry_area"] and error["displacement_increment_relative"]<=ACCEPT["displacement_increment"] and error["stress_increment_relative"]<=ACCEPT["stress_increment"]
                    if not checks:
                        rejected.append({"clock_s":clock,"dt_s":h,"reason":"step refinement","error":error,"wall_s":time.monotonic()-started})
                        dt=h/2
                    else:
                        new={k:trial[k][0] for k in MODES}
                        report={"index":len(accepted)+1,"clock_s":new["nominal"]["clock"],"dt_s":h,
                            "local_error":error,"nominal_whole":trial["whole"][1],"branches":{k:trial[k][1] for k in MODES},
                            "uncertainty":uncertainty(new),"trial_wall_s":time.monotonic()-started,"peak_RSS_bytes":memory()}
                        # Record uninterrupted in-memory vs actual restored
                        # state identity at every anchor; continue restored.
                        states,previous,info=store_step(root,store,identity,new,report,previous)
                        records.append(info|{"clock_s":report["clock_s"],"index":report["index"]})
                        accepted.append(report|info)
                        dt=min(h*1.6,contract["maximum_dt_s"]) if error["stress_increment_relative"]<.0025 and error["displacement_increment_relative"]<.0025 else h
                        print("ACCEPTED_PHYSICAL",report["clock_s"]/YEAR,"years",h/YEAR,error,flush=True)
                write(root/"progress.json",{"clock_s":states["nominal"]["clock"],"accepted":accepted,"rejected":rejected,"checkpoints":records,"status":"RUNNING","elapsed_wall_s":time.monotonic()-t0})
            if stop!="TEN_YEARS_COMPLETE":break
            write(root/f"milestone_{int(target/YEAR)}y.json",{"clock_s":states["nominal"]["clock"],"checkpoint":records[-1]["checkpoint"],"accepted_steps":len(accepted),"rejected_steps":len(rejected),"uncertainty":uncertainty(states)})
            print("PHYSICAL_MILESTONE",int(target/YEAR),"years",flush=True)
    clock=states["nominal"]["clock"]
    result={"status":stop,"clock_s":clock,"one_year":"PASS" if clock>=YEAR else "NOT_REACHED",
        "ten_years":"PASS" if clock>=10*YEAR-1e-5 else "NOT_REACHED","accepted":accepted,"rejected":rejected,
        "checkpoints":records,"history_id":identity["history_id"],"branch_id":identity["branch_id"],
        "final_checkpoint":records[-1]["checkpoint"],"elapsed_wall_s":time.monotonic()-t0,"peak_RSS_bytes":memory(),
        "uncertainty":uncertainty(states),"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","WORLD_HISTORY_advances":0,"M01":0}
    write(root/"result.json",result)
    print("CAMPAIGN_END",stop,clock/YEAR,flush=True)

if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
