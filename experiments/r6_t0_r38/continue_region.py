"""Adaptive physical continuation on the actual R37 regional history, gated by R38 authority."""
from pathlib import Path
import math
import shutil
import sys
import time
import numpy as np
from r38_adaptive import Adaptive,StepRejected,encode,decode,local_error,PARENT_KEYS
from preflight import CODE,PARENT,T2,TARGETS,baseline,accepted_states,parent_anomaly,read,sha,write,ACCEPT
from viscoelastic import Candidate,serialize,restore,vm
from run_candidate import precise_geometry
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.state import AuthorityClass,SupportClass,TimeSupport,SpatialSupport,DomainStateEnvelope
from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.temporal import EventRecord
from arcana_worldsim.r6.checkpoint import CheckpointEnvelope
from arcana_worldsim.r6.identity import thaw_json
from arcana_worldsim.r6.query import HistoryQueryService


def fixture():
    # Adaptive controller verification on an analytic scalar relaxation.
    x=1.;h=1.;t=0.;rejected=0;accepted=0
    steps=[]
    while t<1:
        h=min(h,1-t)
        midpoint=lambda a,dt:a*(1-dt/2)/(1+dt/2)
        full=midpoint(x,h)
        fine=midpoint(midpoint(x,h/2),h/2)
        error=abs(full-fine)
        if error>1e-5:
            h/=2;rejected+=1;continue
        x=fine;t+=h;accepted+=1;steps.append(h)
        if error<1e-5/8:h*=2
    assert rejected>0 and accepted>1 and abs(x-math.exp(-1))<5e-5
    return {"scalar_solution":x,"exact":math.exp(-1),"accepted":accepted,"rejected":rejected,"steps":steps,
            "error_relative_to_exact":abs(x/math.exp(-1)-1),"geometry_gate_separate":True}


def freeze(work):
    contract=read(work/"extension_contract.json")
    assert contract["code_sha256"]==sha(CODE/"preflight.py")
    write(work/"adaptive_fixture.json",fixture())
    write(work/"launch_contract.json",{"extension_contract_sha256":sha(work/"extension_contract.json"),
        "parent_T2_sha256":sha(work/"parent_T2.npz"),"adaptive_sha256":sha(CODE/"r38_adaptive.py"),
        "runner_sha256":sha(Path(__file__)),"fixture_sha256":sha(work/"adaptive_fixture.json"),
        "budget":contract["budget"],"scope":"R38 continuation from actual T2, cumulative uncertainty not reset"})


def sensitivity_initial(c,accepted):
    # Reconstruct only retained R37 comparison branches from the real
    # T0 checkpoint. Main nominal state comes directly from actual T2.
    old=Candidate(PARENT)
    contract=read(PARENT/"physical_contract.json")
    report=read(PARENT/"physical_result.json")
    dt=report["timestep_s"]
    trajectories={"upper":[accepted[0]],"refined":[accepted[0]]}
    for name,mode,n,h,logs in (("upper","upper",2,dt,report["upper_envelope_reports"]),
                                ("refined","nominal",4,dt/2,report["half_step_reports"])):
        for j in range(n):
            state,observed=old.step(trajectories[name][-1],h,mode,contract)
            assert observed==logs[j],f"retained R37 {name} replay differs"
            trajectories[name].append(state)
    result={}
    for name,states in trajectories.items():
        parent,_=parent_anomaly(old,c.props,states)
        result[name]=c.wrap(states[-1],parent)
    return result


def two_steps(c,before,h,mode,count):
    state=before;reports=[]
    for _ in range(count):
        state,r=c.single(state,h/count,mode)
        reports.append(r)
    return state,reports


def uncertainty(c,nominal,upper):
    ref=vm(c.s0)
    error=vm(nominal["state"]["stress"]-upper["state"]["stress"])
    value=float(np.max(np.divide(error,ref,out=np.zeros_like(ref),where=ref>0)))
    # Zero original stress elements are exactly supported separately.
    if np.any((ref==0)&(error>1e-8)):
        raise StepRejected("uncertainty on initially unloaded support")
    return value


def store_step(store,work,contract,main,upper,refined,cumulative,ledger,previous):
    oldcp,oldstate=previous
    state=main["state"]
    history=contract["baseline"]["history_id"];branch=contract["baseline"]["branch_id"]
    parent=(str(oldstate.state_id),)
    provenance=ProvenanceRecord.create(activity="R38_adaptive_regional_continuation",input_refs=parent,
         source_refs=(sha(work/"extension_contract.json"),sha(work/"launch_contract.json")),
         parent_provenance_ids=oldstate.provenance_ids,
         attributes={"authority":"ratified R38 regional extension","canonical":False})
    time_support=TimeSupport(str(state["clock_s"]),"seconds_since_regional_T0","SNAPSHOT")
    spatial=SpatialSupport("R35_plate5_central",state["patch"].element_ids,"eight original triangles")
    scope=dict(history_id=history,branch_id=branch,time_support=time_support,spatial_support=spatial,
        authority_class=AuthorityClass.DERIVED_AUTHORITY,support_class=SupportClass.DERIVED_SUPPORTED,
        provenance_ids=(str(provenance.record_id),),parent_state_ids=parent,model_derived=True,
        applicability={"regional_only":True,"adaptive_R38":True,"canonical":False})
    geometry=precise_geometry(CURRENT_MODEL,state)
    snapshot=DomainStateEnvelope.create(domain="regional_geology",value={"state":state["patch"].snapshot(),
          "physical_geometry":geometry,"parent_thermal_anomaly_J":main["parent"]["heat_J"].tolist(),
          "parent_volume_log_change":main["parent"]["volume_log_change"].tolist(),"cumulative_uncertainty":cumulative,
          "parent_creep_dissipation_J":main["parent"]["creep_dissipation_J"].tolist(),
          "regional_scope":"R38 ratified adaptive continuation"},**scope)
    restart=DomainStateEnvelope.create(domain="regional_geology_restart",
        value={"main":encode(main),"upper":encode(upper),"refined":encode(refined),"cumulative":cumulative,"ledger":ledger},**scope)
    checkpoint=CheckpointEnvelope.create(history_id=history,branch_id=branch,time_key=time_support.time_key,
        restart_state_ids=(str(restart.state_id),),retained_history_state_ids=(str(snapshot.state_id),),
        runtime_identity={"adaptive_sha256":sha(CODE/"r38_adaptive.py"),"runner_sha256":sha(Path(__file__))},
        configuration=contract,seed_lineage={},upstream_dependency_ids=parent,
        restart_compatibility={"R38_contract_sha256":sha(work/"extension_contract.json"),"same_branch":True},
        parent_checkpoint_id=str(oldcp.checkpoint_id))
    event=EventRecord.create(history_id=history,branch_id=branch,time_key=time_support.time_key,
        before_state_ids=parent,after_state_ids=(str(snapshot.state_id),),provenance_refs=(str(provenance.record_id),),
        validation_status="REGIONAL_MODEL_VALIDATED",details={"canonical":False,"dt_s":ledger["dt_s"]})
    store.append_transaction((provenance,snapshot,restart,checkpoint,event))
    return checkpoint,snapshot


def reopen(work,contract,checkpoint_id):
    store=HistoryStore(work/"history")
    cp=next(c for c in store.checkpoints() if str(c.checkpoint_id)==checkpoint_id)
    states=store.find_states(history_id=contract["baseline"]["history_id"],branch_id=contract["baseline"]["branch_id"],
                             domain="regional_geology_restart",time_key=cp.time_key)
    rest=next(s for s in states if str(s.state_id) in cp.restart_state_ids)
    payload=thaw_json(rest.value)
    return store,cp,payload


def run(work):
    global CURRENT_MODEL
    contract=read(work/"extension_contract.json")
    auth=read(work/"authority.json")
    assert auth["conditional_continuation"] is True
    assert auth["extension_contract_sha256"]==sha(work/"extension_contract.json")
    launch=read(work/"launch_contract.json")
    assert launch["extension_contract_sha256"]==sha(work/"extension_contract.json") and launch["adaptive_sha256"]==sha(CODE/"r38_adaptive.py")
    assert launch["runner_sha256"]==sha(Path(__file__))
    assert launch["parent_T2_sha256"]==sha(work/"parent_T2.npz")
    pin=baseline();accepted=accepted_states(pin)
    c=Adaptive(work);CURRENT_MODEL=c
    c.authorized_horizon=contract["updated_limits"]["conservative_proposed_absolute_horizon_s"]
    parent,matches=parent_anomaly(c,c.props,accepted)
    raw=np.load(work/"parent_T2.npz")
    assert all(np.array_equal(raw[k],parent[k]) for k in PARENT_KEYS)
    main=c.wrap(accepted[-1],parent)
    resuming=(work/"attempt_01/continuation_result.json").is_file()
    if not resuming:
        sensitivity=sensitivity_initial(c,accepted)
        upper=sensitivity["upper"];refined=sensitivity["refined"]
        assert abs(uncertainty(c,main,upper)-contract["inherited_uncertainty"]["upper_branch_stress_relative"])<1e-12
    inherited=contract["inherited_uncertainty"]
    cumulative={"bound":inherited["upper_branch_stress_relative"]+inherited["nominal_stress_drift_relative"],
                "upper_actual":inherited["upper_branch_stress_relative"],
                "geometry_lte":inherited["halving_relative"]["displacement"],
                "geometry_abs_error_m":inherited["halving_relative"]["displacement"]*float(np.linalg.norm(main["state"]["displacement"])),
                                "component_abs_errors":{
                    "stress":inherited["halving_relative"]["stress_increment"]*float(np.linalg.norm(main["state"]["stress"]-accepted[0]["stress"])),
                    "creep_strain":inherited["halving_relative"]["creep_strain"]*float(np.linalg.norm(main["state"]["creep_strain"])),
                    **{k:inherited["halving_relative"].get(k,0.)*float(np.linalg.norm(main["parent"][k])) for k in PARENT_KEYS}},
                "state_lte":max(v for k,v in inherited["halving_relative"].items() if k!="displacement"),
                "rigid_projection_max":inherited["rigid_projection_power_fraction"]}
    if resuming:
        prior=read(work/"attempt_01/continuation_result.json")
        store,oldcp,payload=reopen(work,contract,prior["last_checkpoint"])
        main,upper,refined=decode(payload["main"]),decode(payload["upper"]),decode(payload["refined"])
        cumulative=payload["cumulative"]
        assert encode(main)==encode(decode(read(work/"attempt_01/last_state.json")))
        assert prior["continuous_vs_restart_exact"]
        outcomes=list(prior["accepted"]);rejections=list(prior["rejected"])
        elapsed_prior=prior["elapsed_wall_s"]+15.0  # conservative setup allowance
        # Refuse to reset any uncertainty or budget. A new arithmetic
        # variant only changes future GPE evaluation.
        tangent=min(row["tangent_min_s"] for row in outcomes[-1]["nominal_steps"])
        initial_segment=main
        segment_start_index=len(outcomes)
    else:
        shutil.copytree(PARENT/"history",work/"history")
        store=HistoryStore(work/"history")
        oldcp=next(x for x in store.checkpoints() if str(x.checkpoint_id)==T2)
        outcomes=[];rejections=[];elapsed_prior=0.;segment_start_index=0
        tangent=contract["updated_limits"]["tangent_min_s"]
        initial_segment=main
    oldstate=next(x for x in store.states() if str(x.state_id) in oldcp.retained_history_state_ids)
    previous=(oldcp,oldstate)
    dt=contract["updated_limits"]["starting_dt_s"]
    local_cap=contract["updated_limits"]["local_window_cap_s"]
    ladder=[]
    max_steps=contract["budget"]["max_accepted_steps"]
    max_rej=contract["budget"]["max_rejections"]
    start_clock=accepted[-1]["clock_s"]
    time_start=time.monotonic()
    stop="NO_FURTHER_ADMISSIBLE_HORIZON"
    # Preserve the physical extension cap even if tangent time increases.
    targets=[x for x in TARGETS if start_clock<x<c.authorized_horizon]+[c.authorized_horizon]
    for target in targets:
        while main["state"]["clock_s"]<target-1e-10:
            if len(outcomes)>=max_steps or len(rejections)>=max_rej or time.monotonic()-time_start+elapsed_prior>450:
                stop="BUDGET_STOP";break
            clock=main["state"]["clock_s"]
            remaining=(ACCEPT["stress_uncertainty"]-cumulative["bound"])*tangent
            h=min(dt,local_cap,.005*tangent,target-clock,remaining,contract["updated_limits"]["forcing_expiry_s"]-clock)
            if h<1e-4:
                stop="MINIMUM_STEP_OR_CUMULATIVE_UNCERTAINTY_LIMIT";break
            try:
                full,full_report=c.single(main,h,"nominal")
                half,nominal_reports=two_steps(c,main,h,"nominal",2)
                error=local_error(full,half,main)
                if error["geometry"]>ACCEPT["geometry_halving"]:raise StepRejected(f"geometry halving {error['geometry']}")
                if error["state_increment"]>ACCEPT["stress_increment_halving"]:raise StepRejected(f"state halving {error['state_increment']}")
                newupper,upper_reports=two_steps(c,upper,h,"upper",2)
                newref,ref_reports=two_steps(c,refined,h,"nominal",4)
                actual_unc=uncertainty(c,half,newupper)
                # Retain total refinement comparison from actual R37 T0
                # (not restart from it for nominal integration). Compare
                # increments with the original physical prestress/zero
                # accumulated displacement reference.
                initial=c.wrap(accepted[0],{key:np.zeros_like(c.props["mass"]) for key in PARENT_KEYS})
                refined_error=local_error(half,newref,initial)
                if refined_error["geometry"]>ACCEPT["geometry_halving"]:raise StepRejected("cumulative geometry refinement")
                if refined_error["state_increment"]>ACCEPT["stress_increment_halving"]:raise StepRejected("cumulative state refinement")
                reportlist=nominal_reports+upper_reports+ref_reports
                next_tangent=min(r["tangent_min_s"] for r in reportlist)
                newbound=cumulative["bound"]+h/min(tangent,next_tangent)
                if newbound>ACCEPT["stress_uncertainty"]+1e-15 or actual_unc>ACCEPT["stress_uncertainty"]:
                    raise StepRejected("cumulative stress uncertainty")
                abs_geometry=cumulative["geometry_abs_error_m"]+float(np.linalg.norm(full["state"]["displacement"]-half["state"]["displacement"]))
                geom_relative=abs_geometry/max(np.linalg.norm(half["state"]["displacement"]),1e-100)
                absolute={}
                component_relative=[]
                for name in ("stress","creep_strain"):
                    absolute[name]=cumulative["component_abs_errors"][name]+float(np.linalg.norm(full["state"][name]-half["state"][name]))
                    component_relative.append(absolute[name]/max(np.linalg.norm(half["state"][name]-accepted[0][name]),1e-100))
                for name in PARENT_KEYS:
                    absolute[name]=cumulative["component_abs_errors"][name]+float(np.linalg.norm(full["parent"][name]-half["parent"][name]))
                    component_relative.append(absolute[name]/max(np.linalg.norm(half["parent"][name]),1e-100))
                newcum={"bound":newbound,"upper_actual":actual_unc,
                        "geometry_abs_error_m":float(abs_geometry),"component_abs_errors":absolute,
                        "geometry_lte":float(geom_relative),
                        "state_lte":float(max(component_relative)),
                        "rigid_projection_max":max(cumulative["rigid_projection_max"],*(r["rigid_projection_power_fraction"] for r in reportlist))}
                # Accumulated local estimates are a reported budget in
                # addition to independently checked global refinement.
                if newcum["geometry_lte"]>ACCEPT["geometry_halving"]:
                    raise StepRejected("accumulated geometry truncation budget")
                if newcum["state_lte"]>ACCEPT["stress_increment_halving"]:
                    raise StepRejected("accumulated state truncation budget")
            except StepRejected as exc:
                rejections.append({"clock_s":clock,"dt_s":h,"reason":str(exc)})
                dt=h/2
                continue
            main,upper,refined=half,newupper,newref
            cumulative=newcum;tangent=next_tangent
            ledger={"clock_s":main["state"]["clock_s"],"dt_s":h,"local_error":error,"cumulative_refinement":refined_error,
                    "cumulative":cumulative,"nominal_steps":nominal_reports,"upper_steps":upper_reports,"refined_steps":ref_reports}
            cp,snapshot=store_step(store,work,contract,main,upper,refined,cumulative,ledger,previous)
            outcomes.append({"checkpoint":str(cp.checkpoint_id),**ledger})
            store,cp,payload=reopen(work,contract,str(cp.checkpoint_id))
            assert encode(decode(payload["main"]))==encode(main) and encode(decode(payload["upper"]))==encode(upper) and encode(decode(payload["refined"]))==encode(refined)
            main,upper,refined=decode(payload["main"]),decode(payload["upper"]),decode(payload["refined"])
            cumulative=payload["cumulative"]
            previous=(cp,snapshot)
            dt=min(h*1.5,local_cap) if error["geometry"]<ACCEPT["geometry_halving"]/8 else h
        clock=main["state"]["clock_s"]
        if abs(clock-target)<=1e-8:
            ladder.append({"target_s":target,"status":"PASS","checkpoint":str(previous[0].checkpoint_id)})
        else:
            ladder.append({"target_s":target,"status":stop,"last_qualified_s":clock});break
    for target in TARGETS:
        if not any(row["target_s"]==target for row in ladder):
            ladder.append({"target_s":target,"status":"BLOCKED_BY_CUMULATIVE_VALIDITY_OR_BUDGET","last_qualified_s":main["state"]["clock_s"]})
    # Deterministic uninterrupted nominal replay from the actual T2
    # checkpoint using accepted step sequence, not from PRE/T0.
    replay=initial_segment
    for row in outcomes[segment_start_index:]:
        replay,_=two_steps(c,replay,row["dt_s"],"nominal",2)
    assert encode(replay)==encode(main)
    if outcomes:
        latest=HistoryQueryService(store).state_at(history_id=contract["baseline"]["history_id"],branch_id=contract["baseline"]["branch_id"],
            domain="regional_geology",time_key=str(main["state"]["clock_s"]))
        assert str(latest.state.state_id)==str(previous[1].state_id)
    final={"status":"PASS_R38_ADAPTIVE_EXTENSION" if outcomes else "BLOCKED_NO_ACCEPTED_EXTENSION","baseline_checkpoint":T2,
           "last_checkpoint":str(previous[0].checkpoint_id),"accepted_steps":len(outcomes),"rejected_steps":len(rejections),
           "clock_s":main["state"]["clock_s"],"extension_s":main["state"]["clock_s"]-start_clock,"ladder":ladder,
           "accepted":outcomes,"rejected":rejections,"cumulative":cumulative,"continuous_vs_restart_exact":True,
           "elapsed_wall_s":time.monotonic()-time_start+elapsed_prior,"prior_segment_checkpoint_count":segment_start_index,"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8",
           "M01":0,"WORLD_HISTORY_advances":0}
    write(work/"last_state.json",encode(main))
    write(work/"continuation_result.json",final)


if __name__=="__main__":
    work=Path(sys.argv[2])
    if sys.argv[1]=="freeze":freeze(work)
    else:run(work)
