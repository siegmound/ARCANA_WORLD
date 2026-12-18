"""Continue the actual R40 history with independently refined three-branch slabs."""
from campaign import *
import campaign as shared
from centennial import Centennial
import shutil
import sqlite3
import subprocess

def compressed_snapshot(path,state):
    raw=path.with_suffix("")
    digest=snapshot(raw,state)
    with path.open("wb") as stream:
        subprocess.run(["zstd","-q","-1","-T2","-c",str(raw)],stdout=stream,check=True)
    raw.unlink()
    return {"file":path.name,"sha256":sha(path),"raw_sha256":digest,"bytes":path.stat().st_size}

def recover(path,ref):
    assert sha(path)==ref["sha256"]
    raw=path.with_suffix(".restore")
    with raw.open("wb") as stream:
        subprocess.run(["zstd","-q","-d","-c",str(path)],stdout=stream,check=True)
    try:return restore(raw,ref["raw_sha256"])
    finally:raw.unlink()

def anchor(root,store,identity,states,report,previous,db):
    start=time.monotonic()
    refs={k:compressed_snapshot(root/"payloads"/f'{report["index"]:05}_{k}.npz.zst',v) for k,v in states.items()}
    oldcp,oldstate=previous
    provenance=ProvenanceRecord.create(activity="R41 global conservative finite-compensation secular continuation",input_refs=(str(oldstate.state_id),),source_refs=(identity["contract_sha256"],identity["source_geometry_sha256"],identity["initial_prestress_sha256"]),parent_provenance_ids=oldstate.provenance_ids,attributes={"canonical":False})
    restart=DomainStateEnvelope.create(history_id=identity["history_id"],branch_id=identity["branch_id"],domain="global_geodynamics_restart",time_support=TimeSupport(str(states["nominal"]["clock"]),"physical_seconds_since_authorial_T0","SNAPSHOT"),spatial_support=SpatialSupport("SOURCE_global",(),"128880 triangles, 12 plate owners","GLOBAL"),authority_class=AuthorityClass.DERIVED_AUTHORITY,support_class=SupportClass.DERIVED_SUPPORTED,parent_state_ids=(str(oldstate.state_id),),provenance_ids=(str(provenance.record_id),),payload_ref="sha256:"+refs["nominal"]["sha256"],value={"payloads":refs,"report":report},model_derived=True,applicability={"canonical":False,"authorial_regional_material_classes":"global phase-limited continuum candidate"})
    cp=CheckpointEnvelope.create(history_id=identity["history_id"],branch_id=identity["branch_id"],time_key=restart.time_support.time_key,restart_state_ids=(str(restart.state_id),),retained_history_state_ids=(str(restart.state_id),),runtime_identity={"operator_sha256":identity["operator_sha256"]},configuration=identity,seed_lineage={},parent_checkpoint_id=str(oldcp.checkpoint_id),restart_compatibility={"payloads_sha256":{k:v["sha256"] for k,v in refs.items()}})
    recovered={k:recover(root/"payloads"/v["file"],v) for k,v in refs.items()}
    assert all(equal(states[k],recovered[k]) for k in states)
    store.append_transaction((provenance,restart,cp))
    query=HistoryQueryService(HistoryStore(root/"history")).state_at(history_id=identity["history_id"],branch_id=identity["branch_id"],domain="global_geodynamics_restart",time_key=cp.time_key)
    assert str(query.state.state_id)==str(restart.state_id)
    db.executemany("insert into anchors values (?,?,?,?,?,?)",[(report["clock_s"],k,str(cp.checkpoint_id),v["file"],v["sha256"],v["bytes"]) for k,v in refs.items()])
    db.commit()
    return recovered,(cp,restart),{"checkpoint":str(cp.checkpoint_id),"payloads":refs,"checkpoint_wall_s":time.monotonic()-start,"restart_exact":True}

def run(root,work):
    start=time.monotonic()
    signal.signal(signal.SIGTERM,shared.halt)
    signal.signal(signal.SIGINT,shared.halt)
    resource.setrlimit(resource.RLIMIT_AS,(100*2**30,100*2**30))
    parent=work/"physical_campaign"
    inherited=read(parent/"result.json")
    assert inherited["final_checkpoint"]=="r6checkpoint_bf8c624b719b341a03ab3acfddaee1c3d4c5ce6b779c58bfad9586df2c7e1d1b"
    record=inherited["checkpoints"][-1]
    states={k:restore(parent/"payloads"/v["file"],v["sha256"]) for k,v in record["payloads"].items()}
    assert states["nominal"]["clock"]==10*YEAR
    root.mkdir();(root/"payloads").mkdir()
    shutil.copytree(parent/"history",root/"history")
    store=HistoryStore(root/"history")
    cp=next(c for c in store.checkpoints() if str(c.checkpoint_id)==record["checkpoint"])
    previous=(cp,store.read_state(cp.restart_state_ids[0]))
    write(root/"inherited.json",inherited)
    identity=read(parent/"identity_v2.json")
    contract={"parent_checkpoint":str(cp.checkpoint_id),"parent_contract_sha256":identity["contract_sha256"],"acceptance":ACCEPT,"mode_factors":MODES,"basal_eta":"1e19 to 3e20 Pa s exponential age 50 years, multiplied by branch factor","vertical":"finite conservative dual-edge Poiseuille compensation, R40 inherited stock and prestress; external reservoir dissipation","sources":["https://doi.org/10.1002/2016JB013043","https://doi.org/10.1029/2022JB024683","https://esurf.copernicus.org/articles/6/401/2018/esurf-6-401-2018.html","https://link.springer.com/article/10.1007/s10712-010-9100-4"],"targets_years":[100,1000],"source_first_event_year":27123.405,"max_slab_years":50,"initial_slab_years":1,"wall_limit_s":13800,"disk_limit_bytes":500000000000,"RAM_limit_bytes":500000000000,"operator_sha256":sha(Path(__file__).with_name("centennial.py")),"vertical_sha256":sha(Path(__file__).with_name("vertical.py")),"driver_sha256":sha(Path(__file__))}
    write(root/"contract.json",contract)
    identity.update(contract_sha256=sha(root/"contract.json"),operator_sha256=contract["operator_sha256"])
    write(root/"identity.json",identity)
    db=sqlite3.connect(root/"anchors.sqlite")
    db.execute("create table anchors (clock real, mode text, checkpoint text, file text, sha256 text, bytes integer, primary key(clock,mode))")
    for item in inherited["checkpoints"]:
        db.executemany("insert into anchors values (?,?,?,?,?,?)",[(item["clock_s"],k,item["checkpoint"],"R40/"+v["file"],v["sha256"],v["bytes"]) for k,v in item["payloads"].items()])
    db.commit()
    model=Centennial(work/"phase_reference",work/"prestress_volume16")
    records=[];accepted=[];rejected=[];dt=YEAR;status="TARGET_COMPLETE"
    def progress(status):
        write(root/"result.json",{"status":status,"clock_s":states["nominal"]["clock"],"final_checkpoint":str(previous[0].checkpoint_id),"history_id":identity["history_id"],"branch_id":identity["branch_id"],"accepted":accepted,"rejected":rejected,"checkpoints":records,"elapsed_wall_s":time.monotonic()-start,"peak_RSS_bytes":memory(),"uncertainty":uncertainty(states),"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","WORLD_HISTORY_advances":0,"M01":0})
    progress("RUNNING")
    with ThreadPoolExecutor(max_workers=6) as pool:
        for target in (100,1000):
            while states["nominal"]["clock"]<target*YEAR-1e-5:
                clock=states["nominal"]["clock"]
                if shared.STOP or time.monotonic()-start>13200:
                    status="TIME_OR_RESOURCE_STOP";break
                if dt<YEAR/4096:
                    status="MINIMUM_QUALIFIED_STEP";break
                if sum(p.stat().st_size for p in (root/"payloads").iterdir())>150e9:
                    status="DISK_CUSTODY_LIMIT";break
                h=min(dt,target*YEAR-clock,(20 if target==100 else 50)*YEAR)
                tick=time.monotonic()
                jobs={(k,tag):pool.submit(model.step,states[k],h,factor) if tag=="whole" else pool.submit(step_twice,model,states[k],h,factor) for k,factor in MODES.items() for tag in ("whole","half")}
                trial={};errors={}
                for key,job in jobs.items():
                    try:trial[key]=job.result()
                    except Exception as exc:errors["/".join(key)]=str(exc)
                refinement={}
                if not errors:
                    refinement={k:compare(states[k],trial[k,"whole"][0],trial[k,"half"][0]) for k in MODES}
                    for k,err in refinement.items():
                        if any(err[a]>ACCEPT[b] for a,b in (("geometry_area_relative","geometry_area"),("displacement_increment_relative","displacement_increment"),("stress_increment_relative","stress_increment"))):
                            errors[k]="step refinement"
                if errors:
                    rejected.append({"clock_s":clock,"dt_s":h,"reasons":errors,"refinement":refinement,"wall_s":time.monotonic()-tick})
                    dt=h/2
                    print("REJECT",clock/YEAR,h/YEAR,errors,refinement,flush=True)
                else:
                    new={k:trial[k,"half"][0] for k in MODES}
                    report={"index":len(inherited["checkpoints"])+len(records),"clock_s":new["nominal"]["clock"],"dt_s":h,"local_error":refinement,"whole":{k:trial[k,"whole"][1] for k in MODES},"branches":{k:trial[k,"half"][1] for k in MODES},"uncertainty":uncertainty(new),"trial_wall_s":time.monotonic()-tick,"peak_RSS_bytes":memory()}
                    states,previous,info=anchor(root,store,identity,new,report,previous,db)
                    records.append(info|{"clock_s":report["clock_s"],"index":report["index"]})
                    accepted.append(report|info)
                    ratio=max(max(e["stress_increment_relative"]/ACCEPT["stress_increment"],e["displacement_increment_relative"]/ACCEPT["displacement_increment"],e["geometry_area_relative"]/ACCEPT["geometry_area"]) for e in refinement.values())
                    dt=h*min(1.8,max(.85,.85/max(ratio,1e-9)**(1/3)))
                    print("ACCEPT",states["nominal"]["clock"]/YEAR,h/YEAR,refinement,flush=True)
                progress("RUNNING")
            if status!="TARGET_COMPLETE":break
            progress("CENTENNIAL_PASS" if target==100 else "MILLENNIAL_PASS")
            write(root/f"milestone_{target}y.json",{"clock_s":states["nominal"]["clock"],"checkpoint":str(previous[0].checkpoint_id),"uncertainty":uncertainty(states),"accepted_steps":len(accepted),"rejected_steps":len(rejected)})
            print("MILESTONE",target,flush=True)
    progress(status)
    print("END",status,states["nominal"]["clock"]/YEAR,flush=True)

if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
