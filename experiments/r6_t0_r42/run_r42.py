"""Adaptive geodynamic backbone continuation from the actual R41 millennial state."""
from run_r41 import *
from chunks import ChunkStore
from native_return import install
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import profile_r42 as profile

MODEL=None
STATES=None
LIBRARY=None
THREADS=1

def init_worker():
    cpus=sorted(os.sched_getaffinity(0))
    physical=sorted(cpus,key=lambda x:(x>=64,x//16,x%16))
    slot=(mp.current_process()._identity[-1]-1)%6
    # Allocate disjoint physical-core blocks, each within a NUMA node where possible.
    chosen=physical[slot*THREADS:(slot+1)*THREADS]
    if chosen:os.sched_setaffinity(0,set(chosen))
    install(LIBRARY,THREADS)

def trial(job):
    mode,tag,h=job
    start=time.monotonic()
    try:
        state,report=MODEL.step(STATES[mode],h,MODES[mode]) if tag=="whole" else step_twice(MODEL,STATES[mode],h,MODES[mode])
        return (mode,tag),state,report,None,time.monotonic()-start
    except Exception as exc:return (mode,tag),None,None,str(exc),time.monotonic()-start

def anchor(root,store,chunks,identity,states,report,previous):
    start=time.monotonic()
    refs={k:chunks.save(v) for k,v in states.items()}
    oldcp,oldstate=previous
    prov=ProvenanceRecord.create(activity="R42 global geodynamic historical backbone",input_refs=(str(oldstate.state_id),),source_refs=(identity["contract_sha256"],identity["source_geometry_sha256"],identity["initial_prestress_sha256"]),parent_provenance_ids=oldstate.provenance_ids,attributes={"canonical":False})
    restart=DomainStateEnvelope.create(history_id=identity["history_id"],branch_id=identity["branch_id"],domain="global_geodynamics_restart",time_support=TimeSupport(str(states["nominal"]["clock"]),"physical_seconds_since_authorial_T0","SNAPSHOT"),spatial_support=SpatialSupport("SOURCE_global",(),"128880 triangles, 12 plate owners","GLOBAL"),authority_class=AuthorityClass.DERIVED_AUTHORITY,support_class=SupportClass.DERIVED_SUPPORTED,parent_state_ids=(str(oldstate.state_id),),provenance_ids=(str(prov.record_id),),payload_ref="sha256:"+refs["nominal"]["manifest"],value={"payloads":refs,"report":report},model_derived=True,applicability={"canonical":False,"authorial_regional_material_classes":"global phase-limited continuum candidate"})
    cp=CheckpointEnvelope.create(history_id=identity["history_id"],branch_id=identity["branch_id"],time_key=restart.time_support.time_key,restart_state_ids=(str(restart.state_id),),retained_history_state_ids=(str(restart.state_id),),runtime_identity={"operator_sha256":identity["operator_sha256"]},configuration=identity,seed_lineage={},parent_checkpoint_id=str(oldcp.checkpoint_id),restart_compatibility={"payloads_sha256":{k:v["manifest"] for k,v in refs.items()}})
    recovered={k:chunks.load(v["manifest"]) for k,v in refs.items()}
    assert all(equal(states[k],recovered[k]) for k in states)
    store.append_transaction((prov,restart,cp))
    for k,v in refs.items():chunks.add(report["clock_s"],k,v["manifest"],str(cp.checkpoint_id))
    chunks.db.commit()
    assert str(HistoryQueryService(HistoryStore(root/"history")).state_at(history_id=identity["history_id"],branch_id=identity["branch_id"],domain="global_geodynamics_restart",time_key=cp.time_key).state.state_id)==str(restart.state_id)
    return recovered,(cp,restart),{"checkpoint":str(cp.checkpoint_id),"payloads":refs,"checkpoint_wall_s":time.monotonic()-start,"restart_exact":True}

def run(root,parent,r41,library,threads,resume=False,projected=False):
    global MODEL,STATES,LIBRARY,THREADS
    start=time.monotonic();LIBRARY=library;THREADS=threads
    signal.signal(signal.SIGTERM,shared.halt);signal.signal(signal.SIGINT,shared.halt)
    resource.setrlimit(resource.RLIMIT_AS,(48*2**30,48*2**30))
    profile.setup(parent,r41);MODEL=profile.MODEL;STATES=profile.STATES
    inherited=read(r41/"result.json");record=inherited["checkpoints"][-1]
    if not resume:
        root.mkdir();shutil.copytree(r41/"history",root/"history")
    chunks=ChunkStore(root/"chunks");store=HistoryStore(root/"history")
    cp=next(c for c in store.checkpoints() if str(c.checkpoint_id)==record["checkpoint"])
    previous=(cp,store.read_state(cp.restart_state_ids[0]))
    identity=read(r41/"identity.json")
    elapsed_prior=0.;records=[];accepted=[];rejected=[];dt=250*YEAR
    if resume:
        from thermal_corrected import ConservativeCentennial
        MODEL.__class__=ConservativeCentennial
        if projected:
            from endpoint_projection import ProjectedCentennial
            MODEL.__class__=ProjectedCentennial
        old=read(root/"result.json")
        identity=read(root/"identity.json")
        elapsed_prior=old["elapsed_wall_s"]
        records=list(old["checkpoints"]);accepted=list(old["accepted"]);rejected=list(old["rejected"])
        if records:
            last=records[-1]
            STATES={k:chunks.load(v["manifest"]) for k,v in last["payloads"].items()}
            cp=next(c for c in store.checkpoints() if str(c.checkpoint_id)==last["checkpoint"])
            previous=(cp,store.read_state(cp.restart_state_ids[0]))
        version=2 if projected else 1
        shutil.copyfile(root/"contract.json",root/f"contract_v{version}.json")
        shutil.copyfile(root/"identity.json",root/f"identity_v{version}.json")
        write(root/f"result_v{version}.json",old)
        dt=(250 if projected else 500)*YEAR
    census=read(SOURCE/"R6_T0_EVENT_ELIGIBILITY_CENSUS_V3.json")
    event=min((x for x in census["candidates"] if x["earliest_modeled_initiation_elapsed_years"] is not None),key=lambda x:float(x["earliest_modeled_initiation_elapsed_years"]))
    expiry=float(event["earliest_modeled_initiation_elapsed_years"])
    contract={"parent_checkpoint":str(cp.checkpoint_id),"parent_contract_sha256":identity["contract_sha256"],"acceptance":ACCEPT,"mode_factors":MODES,"rheology":"inherited R41 secular Maxwell-plastic with finite compensation, viscosity and prestress memory unchanged","physical_model_sources":["https://doi.org/10.1002/2016JB013043","https://esurf.copernicus.org/articles/6/401/2018/esurf-6-401-2018.html","https://doi.org/10.1029/2007JB004953","https://doi.org/10.1029/2020JF006003"],"SOURCE_event_census_sha256":sha(SOURCE/"R6_T0_EVENT_ELIGIBILITY_CENSUS_V3.json"),"event_pair":event["pair_id"],"event_earliest_year":expiry,"event_disposition":"stop at earliest eligibility bound; no physical rift transfer law admitted","target_years":[10000,100000],"maximum_slab_years":1000,"initial_slab_years":250,"threads_per_job":threads,"max_parallel_jobs":6,"wall_limit_s":13800,"disk_limit_bytes":500000000000,"RAM_limit_bytes":500000000000,"operator_sha256":sha(Path(__file__).with_name("return_kernel.cpp")),"native_binary_sha256":sha(library),"driver_sha256":sha(Path(__file__))}
    if resume:
        contract["thermal_midpoint"]="bounded fixed-point iteration from actual heat endpoint, inherited tolerance unchanged; converged mechanical equilibrium at each updated midpoint"
        contract["GPE_discrete_gradient"]="apply the work-conjugate correction along displacement; independently record uncorrected midpoint residual and enforce original 1e-6 correction bound"
        contract["initial_slab_years"]=250 if projected else 500
        contract["thermal_corrected_sha256"]=sha(Path(__file__).with_name("thermal_corrected.py"))
        contract["operator_sha256"]=contract["thermal_corrected_sha256"]
        contract["previous_execution_wall_s"]=elapsed_prior
        if projected:
            contract["endpoint_projection"]="numerical quasistatic consistency correction inside each physical step, no clock advance or external work; raw defect included in original 1e-8 step energy tolerance; full composite step doubling"
            contract["endpoint_projection_sha256"]=sha(Path(__file__).with_name("endpoint_projection.py"))
            contract["operator_sha256"]=contract["endpoint_projection_sha256"]
    write(root/"contract.json",contract);identity.update(contract_sha256=sha(root/"contract.json"),operator_sha256=contract["operator_sha256"]);write(root/"identity.json",identity)
    write(root/"inherited.json",inherited)
    status="TARGET_COMPLETE"
    def progress(status):
        write(root/"result.json",{"status":status,"clock_s":STATES["nominal"]["clock"],"final_checkpoint":str(previous[0].checkpoint_id),"history_id":identity["history_id"],"branch_id":identity["branch_id"],"accepted":accepted,"rejected":rejected,"checkpoints":records,"elapsed_wall_s":time.monotonic()-start+elapsed_prior,"uncertainty":uncertainty(STATES),"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","WORLD_HISTORY_advances":0,"M01":0})
    progress("RUNNING")
    for target in (10000,expiry):
        while STATES["nominal"]["clock"]<target*YEAR-1e-5:
            clock=STATES["nominal"]["clock"]
            if shared.STOP or time.monotonic()-start+elapsed_prior>13200:
                status="TIME_OR_RESOURCE_STOP";break
            if dt<YEAR/4096:
                status="MINIMUM_QUALIFIED_STEP";break
            if sum(p.stat().st_size for p in chunks.objects.rglob("*.zst"))>150e9:
                status="DISK_CUSTODY_LIMIT";break
            h=min(dt,target*YEAR-clock,1000*YEAR)
            tick=time.monotonic()
            jobs=[(k,tag,h) for k in MODES for tag in ("whole","half")]
            with ProcessPoolExecutor(max_workers=6,mp_context=mp.get_context("fork"),initializer=init_worker) as pool:
                results=list(pool.map(trial,jobs))
            values={key:(state,report) for key,state,report,error,elapsed in results if error is None}
            errors={"/".join(key):error for key,state,report,error,elapsed in results if error is not None}
            refinement={}
            if not errors:
                refinement={k:compare(STATES[k],values[k,"whole"][0],values[k,"half"][0]) for k in MODES}
                for k,err in refinement.items():
                    if any(err[a]>ACCEPT[b] for a,b in (("geometry_area_relative","geometry_area"),("displacement_increment_relative","displacement_increment"),("stress_increment_relative","stress_increment"))):
                        errors[k]="step refinement"
            if errors:
                rejected.append({"clock_s":clock,"dt_s":h,"reasons":errors,"refinement":refinement,"wall_s":time.monotonic()-tick})
                dt=h/2
                print("REJECT",clock/YEAR,h/YEAR,errors,refinement,flush=True)
            else:
                new={k:values[k,"half"][0] for k in MODES}
                report={"index":50+len(records),"clock_s":new["nominal"]["clock"],"dt_s":h,"local_error":refinement,"whole":{k:values[k,"whole"][1] for k in MODES},"branches":{k:values[k,"half"][1] for k in MODES},"uncertainty":uncertainty(new),"trial_wall_s":time.monotonic()-tick,"job_wall_s":{"/".join(key):elapsed for key,state,report,error,elapsed in results},"thermal_corrected":resume,"endpoint_projected":projected}
                STATES,previous,info=anchor(root,store,chunks,identity,new,report,previous)
                records.append(info|{"clock_s":report["clock_s"],"index":report["index"]});accepted.append(report|info)
                ratio=max(max(e["stress_increment_relative"]/ACCEPT["stress_increment"],e["displacement_increment_relative"]/ACCEPT["displacement_increment"],e["geometry_area_relative"]/ACCEPT["geometry_area"]) for e in refinement.values())
                dt=h*min(1.8,max(.85,.85/max(ratio,1e-9)**(1/3)))
                print("ACCEPT",STATES["nominal"]["clock"]/YEAR,h/YEAR,refinement,flush=True)
            progress("RUNNING")
        if status!="TARGET_COMPLETE":break
        write(root/f"milestone_{int(target)}y.json",{"clock_s":STATES["nominal"]["clock"],"checkpoint":str(previous[0].checkpoint_id),"uncertainty":uncertainty(STATES),"accepted_steps":len(accepted),"rejected_steps":len(rejected)})
        if target==expiry:status="SOURCE_EVENT_GATE"
        progress(status)
    progress(status);print("END",status,STATES["nominal"]["clock"]/YEAR,flush=True)
if __name__=="__main__":
    run(*map(Path,sys.argv[1:5]),int(sys.argv[5]),resume=any(x in sys.argv[6:] for x in ("--thermal-resume","--projected-resume")),projected="--projected-resume" in sys.argv[6:])
