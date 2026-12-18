"""Ratified pair-level SOURCE eligibility continuation from the paused R44 checkpoint."""
import argparse
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import resource
import signal
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import run_r42 as native
from run_r41 import (Centennial, MODES, YEAR, ACCEPT, read, write, compare,
    uncertainty, HistoryStore, HistoryQueryService, ProvenanceRecord,
    DomainStateEnvelope, TimeSupport, SpatialSupport, AuthorityClass,
    SupportClass, CheckpointEnvelope, restore)
from endpoint_projection import ProjectedCentennial
from physical_audit import energy_audit
from secular import vm
from global_initialization import RADIUS
from replay_msrs import bits_state
from restart_writer import RestartWriter
from guard_audit import paths, CHECKPOINT
from arcana_g47_archive import sha
from causal_archive import durable_install, json_bytes

STOP=False
EXTENDED_LIBRARY=None
def halt(sig,frame):
    global STOP
    STOP=True

def unpack(writer,checkpoint,mode):
    key=writer.committed(checkpoint)["manifests"][mode]
    result={};geo={};chemical={}
    for name in writer.archive.manifest(key):
        if name=="restart_envelope":continue
        value=writer.query(checkpoint,mode,name)
        if name.startswith("geo/"):
            parts=name.split("/")
            if len(parts)==3:chemical[int(parts[2])]=value
            else:geo[parts[1]]=value
        else:result[name]=value
    result["clock"]=float(result["clock"])
    geo["chemical"]=tuple(chemical[i] for i in sorted(chemical))
    result["geo"]=geo
    return result

def signed_faces(radial,faces):
    a,b,c=np.moveaxis(radial[faces],1,0)
    return np.einsum("ij,ij->i",a,np.cross(b,c))

def postflight(model,initial,before,state,mode,affected,orientation):
    m=model.m
    det=signed_faces(np.asarray(state["geo"]["radial"],float),m.faces)
    if np.any(det*orientation<=0):raise ValueError("oriented spherical face inversion")
    mass=float(np.max(abs(state["geo"]["mass"]/m.columns.mass0-1)))
    angular=float(np.max(np.linalg.norm(state["u"].reshape(-1,2),axis=1))/RADIUS)
    area_step=float(np.max(abs(state["geo"]["face"]/before["geo"]["face"]-1)))
    audit=energy_audit(model,initial,state)
    direct=m.columns.true_delta(initial["geo"],state["geo"])
    gpe=float(abs(direct-audit["GPE_change_J"])/max(abs(direct)+abs(audit["GPE_change_J"]),1))
    if mass>ACCEPT["mass"] or angular>=.001 or area_step>=.001 or audit["cumulative_energy_relative"]>ACCEPT["energy"] or gpe>ACCEPT["energy"]:
        raise ValueError(f"independent balance/geometry {mass=} {angular=} {area_step=} {gpe=} energy={audit['cumulative_energy_relative']}")
    resultant=np.zeros((m.nt,3));ratio=np.zeros(m.nt);phase=np.inf
    for i,sample in enumerate(model.samples):
        C,cap,w,T,P,margin,V=model.coefficients(sample,state["geo"],state["heat"]/model.capacity,mode)
        valid=w>0
        ratio[valid]=np.maximum(ratio[valid],vm(state["stress"][i][valid])/cap[valid])
        phase=min(phase,float(np.min(margin[valid])))
        resultant+=w[:,None]*state["stress"][i]
    residual=np.asarray(state["geo"]["force"],float).ravel()-m.internal(resultant)-state["basal"]
    relative=float(np.linalg.norm(residual)/max(np.linalg.norm(state["basal"]),np.linalg.norm(m.internal(resultant)),1.))
    if phase<=0 or ratio.max()>1+1e-12 or relative>ACCEPT["equilibrium"]:
        raise ValueError(f"independent material/equilibrium {phase=} {relative=} yield={ratio.max()}")
    local={edge:{"faces":faces,"yield":ratio[faces].tolist(),"step_area_ratio":np.asarray(state["geo"]["face"][faces]/before["geo"]["face"][faces],float).tolist()} for edge,faces in affected.items()}
    return {"mass_relative":mass,"angular_reference_drift":angular,"area_step_max":area_step,"energy":audit,"direct_GPE_relative":gpe,"phase_margin_K":phase,"max_yield_ratio":float(ratio.max()),"equilibrium_relative":relative,"minimum_oriented_determinant":float(np.min(det*orientation)),"event_support":local}

def validate_reports(report):
    for v in report:
        if not (v["equilibrium_relative"]<=ACCEPT["equilibrium"] and v["energy_relative"]<=ACCEPT["energy"] and v["vertical_energy_relative"]<=ACCEPT["energy"] and v["mass_relative"]<=ACCEPT["mass"] and v["thermal_relative"]<=ACCEPT["energy"] and v["constitutive_max_relative"]<=ACCEPT["constitutive"] and v["final_vertical_max_yield_ratio"]<=1+1e-12 and v["final_vertical_phase_margin_K"]>0 and v["midpoint_material_log_drift"]<=ACCEPT["thermal_property_drift"] and v["max_angular_reference_drift"]<.001 and v["max_face_area_step_change"]<.001):
            raise ValueError("native acceptance gate")

def init_worker():
    native.init_worker()
    if EXTENDED_LIBRARY is not None:
        import zero_increment_endpoint
        from extended_kernel import load
        zero_increment_endpoint.reference=load(EXTENDED_LIBRARY,native.THREADS)

def execute_trials(model,states,library,h,only_half=False):
    native.MODEL=model;native.STATES=states;native.LIBRARY=library;native.THREADS=8
    jobs=[(mode,tag,h) for mode in MODES for tag in (("half",) if only_half else ("whole","half"))]
    with ProcessPoolExecutor(max_workers=len(jobs),mp_context=mp.get_context("fork"),initializer=init_worker) as pool:
        return list(pool.map(native.trial,jobs))

def main(work,contract_path,audit_path):
    global EXTENDED_LIBRARY
    started=time.monotonic()
    signal.signal(signal.SIGTERM,halt);signal.signal(signal.SIGINT,halt)
    resource.setrlimit(resource.RLIMIT_AS,(32*2**30,32*2**30))
    c=read(contract_path);a=read(audit_path)
    assert c["guard_audit_sha256"]==sha(audit_path)
    assert all(sha(Path(__file__).parent/k)==v for k,v in c["code_sha256"].items())
    assert c["acceptance"]==ACCEPT and c["mode_factors"]==MODES
    assert read(work.parent/"parent_replay.json")["verdict"]=="PASS_MSRS_REPLAY"
    assert "156 passed" in (work.parent/"regression.txt").read_text()
    assert read(work/"transfer_result.json")["verdict"]=="PASS_ZERO_TIME_PARENT_TRANSFER"
    prior=read(work/"result.json") if (work/"result.json").exists() else None
    if prior is not None:
        assert (prior["status"],c.get("recovery_authority")) in {("TIME_OR_RESOURCE_STOP","RATIFIED_GROUPED_SOURCE_PAIR_CONTINUATION"),("RECOVERED_FIRST_ACCEPTED","RECOVERABLE_SOFTWARE_FAILURE_SAME_CAMPAIGN_BUDGET"),("TIME_OR_RESOURCE_STOP","NUMERICAL_GPE_CORRECTION_SAME_CAMPAIGN_BUDGET"),("PRECISION_GATE_STOP","NUMERICAL_GPE_CORRECTION_SAME_CAMPAIGN_BUDGET"),("TIME_OR_RESOURCE_STOP","VERIFIED_RUNTIME_OPTIMIZATION_SAME_CAMPAIGN_BUDGET")}
        if c.get("recovery_authority")=="NUMERICAL_GPE_CORRECTION_SAME_CAMPAIGN_BUDGET":
            assert c["prior_execution_wall_s"]<c["limits"]["trial_cutoff_s"]
        assert prior["final_checkpoint"]==c["recovered_checkpoint"]
    r42,_=paths("R42","R6_T0_P1R42_20261218_NEW01","r42-fair.tar.zst")
    r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    lib=r42/"return_kernel.so"
    assert sha(lib)==c["native_binary_sha256"]
    native_extended=c.get("native_extended",False)
    if native_extended:
        EXTENDED_LIBRARY=work.parent/"return_extended.so"
        assert sha(EXTENDED_LIBRARY)==c["native_extended_binary_sha256"]
        assert read(work.parent/"extended_replay.json")["verdict"]=="PASS_NATIVE_EXTENDED_REPLAY"
    pair_preflight=read(work.parent/"pair_preflight.json")
    assert sha(work.parent/"pair_preflight.json")==c["pair_preflight_sha256"]
    assert pair_preflight["verdict"]=="PASS_PRE_ADJUDICATED_EXISTING_PAIRS"
    assert pair_preflight["checkpoint"]==prior["final_checkpoint"]
    stable = c.get("stable_GPE",False)
    precise = c.get("precise_endpoint",False)
    zero_increment = c.get("zero_increment_identity",False)
    hybrid=c.get("hybrid_endpoint",False)
    if hybrid:
        from hybrid_endpoint import HybridProjectedCentennial
        model=HybridProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    elif zero_increment:
        from zero_increment_endpoint import ZeroIncrementProjectedCentennial
        model=ZeroIncrementProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    elif precise:
        from precise_endpoint import PreciseProjectedCentennial
        model=PreciseProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    elif stable:
        from stable_midpoint import StableProjectedCentennial
        model=StableProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    else:
        model=ProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    assert model.m.columns.mesh.normalized_sha256==c["mesh_sha256"]
    orientation=np.sign(signed_faces(model.m.columns.radial,model.m.faces))
    store=HistoryStore(work/"history")
    writer=RestartWriter(work/"archive",codecs=(("shuffle",1),("xor_shuffle",1)))
    previous=prior["final_checkpoint"] if prior else CHECKPOINT
    cp=next(x for x in store.checkpoints() if str(x.checkpoint_id)==previous)
    old_state=store.read_state(cp.restart_state_ids[0])
    states={k:unpack(writer,previous,k) for k in MODES}
    initial_refs=read(r40/"physical_campaign/result.json")["checkpoints"][0]["payloads"]
    initial={k:restore(r40/"physical_campaign/payloads"/initial_refs[k]["file"],initial_refs[k]["sha256"]) for k in MODES}
    references=writer.committed(previous)["manifests"]
    edge_rows={r["boundary_id"]:r for r in a["edge_rows"]}
    event_queue=c["P09"]["known_future_reference_crossings"]
    admitted=list(c["P09"]["current_events"])
    events=[dict(x,disposition="CONDITIONAL_CONTINUUM_ELIGIBILITY_REVIEW_PASS",checkpoint=previous,physical_event=False) for x in admitted]
    history=c["history_id"];branch=c["branch_id"]
    contract_sha=sha(contract_path)
    accepted=list(prior["accepted"]) if prior else [];rejected=list(prior["rejected"]) if prior else [];records=list(prior["checkpoints"]) if prior else []
    clock=prior["clock_s"] if prior else c["clock_s"]
    elapsed_prior=c.get("prior_execution_wall_s",0.)
    dt=min(250*YEAR,event_queue[0]["clock_s"]-clock) if not prior else json.loads(writer.query(previous,"nominal","restart_envelope").tobytes())["controller"]["next_dt_s"]
    if prior:
        events=list(prior["events"])
        already={(r["boundary_id"],r["threshold_m"]) for r in events}
        event_queue=[r for r in event_queue if (r["boundary_id"],r["threshold_m"]) not in already]
        admitted=list(events)
    if native_extended and prior:
        # The previous accepted step may have been shortened by an event.
        # Derive a fresh proposal from its actual local truncation error;
        # every new trial still passes all original whole/half criteria.
        last=accepted[-1]
        q=max(max(x["stress_increment_relative"]/ACCEPT["stress_increment"],x["displacement_increment_relative"]/ACCEPT["displacement_increment"],x["geometry_area_relative"]/ACCEPT["geometry_area"]) for x in last["local_error"].values())
        dt=min(1000*YEAR,last["dt_s"]*.85/max(q,1e-9)**(1/3))
    pair_reviews=dict(pair_preflight["pairs"])
    reviewed_pairs={tuple(x["pair"]) for x in pair_reviews.values()}
    edges_by_pair={}
    for edge,row in edge_rows.items():
        edges_by_pair.setdefault(tuple(row["pair"]),{})[edge]=row["face_ids"]
    target=c["target_s"]
    clock_eps=c["clock_representational_tolerance_s"]
    status="RUNNING"
    operator_identity=sha(Path(__file__).with_name("hybrid_endpoint.py")) if hybrid else sha(Path(__file__).with_name("zero_increment_endpoint.py")) if zero_increment else sha(Path(__file__).with_name("precise_endpoint.py")) if precise else sha(Path(__file__).with_name("stable_midpoint.py")) if stable else sha(Path(__file__))
    operator_kind="STABLE_GPE_HYBRID_ENDPOINT" if hybrid else "STABLE_GPE_ZERO_INCREMENT_NATIVE_EXTENDED" if native_extended else "STABLE_GPE_ZERO_INCREMENT_ENDPOINT" if zero_increment else "STABLE_GPE_PRECISE_ENDPOINT" if precise else "STABLE_GPE_GAUSS" if stable else "R42_PROJECTED"
    qualification_needed=True
    last_wall=0.
    segment_start=clock
    review_end=min(clock+1000*YEAR,min((r["clock_s"] for r in event_queue if tuple(r["pair"]) not in reviewed_pairs),default=target),target)
    assert abs(review_end-pair_preflight["next_forcing_review_s"])<=clock_eps
    def progress(status):
        write(work/"result.json",{"status":status,"clock_s":clock,"target_s":target,"final_checkpoint":previous,"history_id":history,"branch_id":branch,"accepted":accepted,"rejected":rejected,"checkpoints":records,"events":events,"reviewed_pairs":pair_reviews,"pair_policy":"FIRST_CROSSING_PER_EXISTING_PAIR_AND_ANALYTIC_EDGE_SUPPORT_UPDATES","next_guard_s":review_end,"elapsed_wall_s":elapsed_prior+time.monotonic()-started,"uncertainty":uncertainty(states),"new_physical_times":len(records),"inherited_checkpoints":105,"CANON_R_G_SCOPE":"PASS","T0-R-D":"CLOSED_1_OF_8","WORLD_HISTORY_advances":0,"M01":0})
    progress(status)
    try:
        while clock<target-clock_eps:
            if STOP or elapsed_prior+time.monotonic()-started+max(2*last_wall,300)>c["limits"]["trial_cutoff_s"]:
                status="TIME_OR_RESOURCE_STOP";break
            if math.fsum(p.stat().st_blocks*512 for p in (work/"archive").rglob("*") if p.is_file())>c["limits"]["new_campaign_disk_bytes"]-2e9:
                status="DISK_CUSTODY_LIMIT";break
            h=min(dt,review_end-clock,target-clock,1000*YEAR)
            if h<YEAR/4096:
                status="MINIMUM_QUALIFIED_STEP";break
            reaching=abs(clock+h-review_end)<=clock_eps
            crossed=[r for r in event_queue if r["clock_s"]<=clock+h+clock_eps]
            crossing_pairs={tuple(r["pair"]) for r in crossed}
            new_pairs=crossing_pairs-reviewed_pairs
            if any(tuple(r["pair"]) in new_pairs and abs(r["clock_s"]-(clock+h))>clock_eps for r in crossed):
                status="UNADJUDICATED_PAIR_GUARD";break
            affected={edge:faces for pair in crossing_pairs for edge,faces in edges_by_pair[pair].items()}
            print("TRIAL",clock/YEAR,h/YEAR,"expiry",review_end/YEAR,"planned crossing",len(crossed),"new pairs",len(new_pairs),flush=True)
            tick=time.monotonic()
            rows=execute_trials(model,states,lib,h)
            errors={f"{k}/{tag}":error for (k,tag),actual,report,error,elapsed in rows if error is not None}
            values={key:(actual,report) for key,actual,report,error,elapsed in rows if error is None}
            refined={};audit_result={}
            if not errors:
                try:
                    for mode in MODES:
                        whole,wr=values[mode,"whole"];half,hr=values[mode,"half"]
                        validate_reports([wr,*hr])
                        refined[mode]=compare(states[mode],whole,half)
                        x=refined[mode]
                        if x["geometry_area_relative"]>ACCEPT["geometry_area"] or x["displacement_increment_relative"]>ACCEPT["displacement_increment"] or x["stress_increment_relative"]>ACCEPT["stress_increment"]:raise ValueError(f"{mode} temporal refinement")
                        audit_result[mode]=postflight(model,initial[mode],states[mode],half,MODES[mode],affected,orientation)
                except (ValueError,AssertionError) as exc:errors["postflight"]=str(exc)
            last_wall=time.monotonic()-tick
            if errors:
                rejected.append({"clock_s":clock,"dt_s":h,"reasons":errors,"refinement":refined,"wall_s":last_wall})
                print("REJECT",errors,flush=True)
                dt=h/2
                progress("RUNNING")
                if precise and any("extended endpoint constitutive" in x for x in errors.values()):
                    status="PRECISION_GATE_STOP";break
                if len(rejected)>=32:status="REJECTION_BUDGET";break
                continue
            new={k:values[k,"half"][0] for k in MODES}
            endpoint=new["nominal"]["clock"]
            if abs(endpoint-(clock+h))>clock_eps or any(v["clock"]!=endpoint for v in new.values()):
                status="BRANCH_CLOCK_MISMATCH";break
            # Before first admitted physical commit, replay from the actual
            # reopened causal predecessor, without changing its state.
            if qualification_needed:
                restarted={k:unpack(writer,previous,k) for k in MODES}
                repeat=execute_trials(model,restarted,lib,h,only_half=True)
                if any(error is not None or bits_state(actual)!=bits_state(new[k]) for (k,tag),actual,report,error,elapsed in repeat):
                    status="QUALIFICATION_RESTART_FAIL";break
                durable_install(work/"grouped_first_step_replay.json",json_bytes({"checkpoint":previous,"dt_s":h,"numeric_bits_exact":True,"branches":list(MODES),"operator_kind":operator_kind}))
                qualification_needed=False
            pair_updates={}
            for pair in sorted(new_pairs):
                key=":".join(map(str,pair));edges=edges_by_pair[pair]
                per_mode={}
                for mode in MODES:
                    local=audit_result[mode]["event_support"]
                    assert set(edges)<=set(local)
                    ratios=[v for edge in edges for v in local[edge]["yield"]]
                    areas=[v for edge in edges for v in local[edge]["step_area_ratio"]]
                    assert max(ratios)<=1+1e-12 and min(areas)>0
                    per_mode[mode]={"max_yield_ratio":max(ratios),"area_step_ratio_range":[min(areas),max(areas)],"phase_margin_K":audit_result[mode]["phase_margin_K"]}
                pair_updates[key]={"pair":list(pair),"edge_count":len(edges),"full_support_verified":True,"review_clock_s":endpoint,"preceding_checkpoint":previous,"modes":per_mode,"authority":"R44 ratified conditional existing continuum; actual rift state UNKNOWN"}
            new_events=[]
            for x in crossed:
                pair=tuple(x["pair"]);key=":".join(map(str,pair))
                review=pair_updates.get(key,pair_reviews.get(key))
                assert review is not None
                new_events.append(dict(x,disposition="CONDITIONAL_PAIR_FIRST_ELIGIBILITY_REVIEW_PASS" if pair in new_pairs else "PRE_ADJUDICATED_PAIR_ANALYTIC_ELIGIBILITY",physical_event=False,bracket_clock_s=[clock,endpoint],preceding_checkpoint=previous,pair_review_clock_s=review["review_clock_s"],materialized_state_at_crossing=abs(x["clock_s"]-endpoint)<=clock_eps))
            next_queue=[r for r in event_queue if r not in crossed]
            next_reviewed=reviewed_pairs|new_pairs
            next_review=min(endpoint+1000*YEAR,min((r["clock_s"] for r in next_queue if tuple(r["pair"]) not in next_reviewed),default=target),target) if reaching else review_end
            ratio=max(max(x["stress_increment_relative"]/ACCEPT["stress_increment"],x["displacement_increment_relative"]/ACCEPT["displacement_increment"],x["geometry_area_relative"]/ACCEPT["geometry_area"]) for x in refined.values())
            next_dt=min(1000*YEAR,h*(max(.5,.85/max(ratio,1e-9)**(1/3)) if native_extended else min(1.8,max(.85,.85/max(ratio,1e-9)**(1/3)))))
            report={"operator_kind":operator_kind,"operator_sha256":operator_identity,"native_extended_binary_sha256":c.get("native_extended_binary_sha256"),"clock_s":endpoint,"dt_s":h,"forcing_segment_start_s":segment_start,"forcing_segment_end_s":review_end,"whole":{k:values[k,"whole"][1] for k in MODES},"branches":{k:values[k,"half"][1] for k in MODES},"local_error":refined,"independent_postflight":audit_result,"events":new_events,"pair_review_receipts":pair_updates,"wall_s":last_wall,"uncertainty":uncertainty(new)}
            envelope={"mesh_sha256":c["mesh_sha256"],"operator_sha256":operator_identity,"forcing":{"contract_sha256":contract_sha,"current_segment_start_s":endpoint if reaching else segment_start,"valid_until_s":next_review,"driver":"unchanged external Euler reference"},"event_state":{"threshold_interval_m":[5000.,30000.],"weakness":"UNKNOWN","actual_physical_rift_state":None,"edge_ids":list(edge_rows),"latent_E_m":[max(0.,r["source_normal_m_per_year"])*endpoint/YEAR for r in edge_rows.values()],"eligibility_crossings":[x["boundary_id"] for x in admitted+crossed],"pending_crossings":next_queue,"reviewed_pairs":pair_reviews|pair_updates,"pair_policy":"FIRST_CROSSING_AND_ANALYTIC_SUPPORT_UPDATES"},"controller":{"clock_s":endpoint,"next_dt_s":next_dt,"accepted_steps":len(accepted)+1,"rejected_steps":len(rejected)},"authority":"R44_CONDITIONAL_EXPERIMENTAL_CONTINUUM"}
            prepared=writer.prepare((history,branch,endpoint),previous,new,envelope,references)
            manifests=writer.manifest_keys(prepared)
            prov=ProvenanceRecord.create(activity="R44 conditional external Euler renewal and shared continuum",input_refs=(str(old_state.state_id),),source_refs=(contract_sha,c["mesh_sha256"],c["parent_operator_sha256"]),parent_provenance_ids=old_state.provenance_ids,attributes={"canonical":False})
            restart=DomainStateEnvelope.create(history_id=history,branch_id=branch,domain="global_geodynamics_restart",time_support=TimeSupport(str(endpoint),"physical_seconds_since_authorial_T0","SNAPSHOT"),spatial_support=SpatialSupport("SOURCE_global",(),"128880 triangles, 12 plate owners","GLOBAL"),authority_class=AuthorityClass.DERIVED_AUTHORITY,support_class=SupportClass.DERIVED_SUPPORTED,parent_state_ids=(str(old_state.state_id),),provenance_ids=(str(prov.record_id),),payload_ref="sha256:"+manifests["nominal"],value={"payloads":manifests,"report":report},model_derived=True,applicability={"canonical":False,"conditional_external_forcing":True})
            checkpoint=CheckpointEnvelope.create(history_id=history,branch_id=branch,time_key=restart.time_support.time_key,restart_state_ids=(str(restart.state_id),),retained_history_state_ids=(str(restart.state_id),),runtime_identity={"operator_sha256":operator_identity,"parent_operator_sha256":c["parent_operator_sha256"],"native_binary_sha256":c["native_binary_sha256"],"native_extended_binary_sha256":c.get("native_extended_binary_sha256")},configuration={"contract_sha256":contract_sha,"mesh_sha256":c["mesh_sha256"]},seed_lineage={},parent_checkpoint_id=previous,restart_compatibility={"payloads_sha256":manifests})
            cp_id=str(checkpoint.checkpoint_id)
            references=writer.publish((history,branch,endpoint),cp_id,previous,prepared)
            store.append_transaction((prov,restart,checkpoint))
            writer.reconcile((history,branch,endpoint),cp_id,previous,references,store,{"kind":"ACCEPTED_PHYSICAL_STEP","report_sha256":__import__("hashlib").sha256(json_bytes(report)).hexdigest(),"events":new_events,"pair_reviews":pair_updates})
            events.extend(dict(ev,checkpoint=cp_id) for ev in new_events)
            admitted.extend(crossed);event_queue=next_queue
            pair_reviews.update({key:dict(review,review_checkpoint=cp_id) for key,review in pair_updates.items()})
            reviewed_pairs=next_reviewed
            previous=cp_id;old_state=restart;states=new;clock=endpoint;dt=next_dt
            if reaching:segment_start=clock;review_end=next_review
            records.append({"checkpoint":cp_id,"clock_s":clock,"manifests":references,"parent":checkpoint.parent_checkpoint_id})
            accepted.append(report|{"checkpoint":cp_id})
            print("ACCEPT",clock/YEAR,"dt",h/YEAR,"events",len(new_events),"seconds",time.monotonic()-tick,flush=True)
            progress("RUNNING")
        if clock>=target-clock_eps:status="TARGET_COMPLETE"
        elif status=="RUNNING":status="UNRESOLVED_STOP"
    except BaseException:
        status="EXECUTION_ERROR"
        raise
    finally:
        progress(status)
        writer.close()
    print("END",status,clock/YEAR,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("work",type=Path);p.add_argument("contract",type=Path);p.add_argument("audit",type=Path)
    a=p.parse_args();main(a.work,a.contract,a.audit)
