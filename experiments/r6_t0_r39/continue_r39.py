"""R39 continuation from actual R38 checkpoint; preserve every historical gate."""
from recovery import DiagnosticAdaptive, StepRejected, encode, decode, PARENT_KEYS
from continue_region import *
from preflight import read,write,sha,baseline,accepted_states,ACCEPT
import math
import shutil
import time

def store_step(store,work,contract,main,upper,refined,cumulative,ledger,previous):
    oldcp,oldstate=previous
    state=main["state"]
    history=contract["baseline"]["history_id"];branch=contract["baseline"]["branch_id"]
    parent=(str(oldstate.state_id),)
    provenance=ProvenanceRecord.create(activity="R39_guard_attributed_regional_continuation",input_refs=parent,
         source_refs=(sha(work/"extension_contract.json"),sha(work/"launch_contract.json")),
         parent_provenance_ids=oldstate.provenance_ids,
         attributes={"authority":"ratified R39 regional recovery","canonical":False})
    time_support=TimeSupport(str(state["clock_s"]),"seconds_since_regional_T0","SNAPSHOT")
    spatial=SpatialSupport("R35_plate5_central",state["patch"].element_ids,"eight original triangles")
    scope=dict(history_id=history,branch_id=branch,time_support=time_support,spatial_support=spatial,
        authority_class=AuthorityClass.DERIVED_AUTHORITY,support_class=SupportClass.DERIVED_SUPPORTED,
        provenance_ids=(str(provenance.record_id),),parent_state_ids=parent,model_derived=True,
        applicability={"regional_only":True,"adaptive_R39":True,"canonical":False})
    geometry=precise_geometry(CURRENT_MODEL,state)
    snapshot=DomainStateEnvelope.create(domain="regional_geology",value={"state":state["patch"].snapshot(),
          "physical_geometry":geometry,"parent_thermal_anomaly_J":main["parent"]["heat_J"].tolist(),
          "parent_volume_log_change":main["parent"]["volume_log_change"].tolist(),"cumulative_uncertainty":cumulative,
          "parent_creep_dissipation_J":main["parent"]["creep_dissipation_J"].tolist(),
          "regional_scope":"R39 ratified guard-attributed continuation"},**scope)
    restart=DomainStateEnvelope.create(domain="regional_geology_restart",
        value={"main":encode(main),"upper":encode(upper),"refined":encode(refined),"cumulative":cumulative,"ledger":ledger},**scope)
    checkpoint=CheckpointEnvelope.create(history_id=history,branch_id=branch,time_key=time_support.time_key,
        restart_state_ids=(str(restart.state_id),),retained_history_state_ids=(str(snapshot.state_id),),
        runtime_identity={"adaptive_sha256":sha(Path(__file__).with_name("recovery.py")),"runner_sha256":sha(Path(__file__))},
        configuration=contract,seed_lineage={},upstream_dependency_ids=parent,
        restart_compatibility={"R39_contract_sha256":sha(work/"extension_contract.json"),"same_branch":True},
        parent_checkpoint_id=str(oldcp.checkpoint_id))
    event=EventRecord.create(history_id=history,branch_id=branch,time_key=time_support.time_key,
        before_state_ids=parent,after_state_ids=(str(snapshot.state_id),),provenance_refs=(str(provenance.record_id),),
        validation_status="REGIONAL_MODEL_VALIDATED",details={"canonical":False,"dt_s":ledger["dt_s"]})
    store.append_transaction((provenance,snapshot,restart,checkpoint,event))
    return checkpoint,snapshot


def main(work,parent):
    global CURRENT_MODEL
    prior=read(parent/"continuation_result.json")
    original=read(parent/"extension_contract.json")
    precision=read(work/"precision.json")
    # Two independent calculations agree; use measured upper branch drift
    # to select a strictly interior step and retain the original 1e-4 floor.
    rows=[r for r in precision if r["dt_s"]==.0001]
    assert all(r["status"]=="PASS" for r in rows)
    a=rows[-1]["evaluations"][0]["diagnostics"]["forcing_drift"]
    b=rows[-1]["evaluations"][2]["diagnostics"]["forcing_drift"]
    slope=(b-a)/.0001
    remaining=(ACCEPT["parameter_drift"]-a)/slope
    h=math.floor(.9*remaining/.0001)*.0001
    assert h>=.0001 and h<=.001
    contract=original|{"R39_authority":{"regional_only":True,"max_accepted_steps":256,"max_rejections":64,"wall_s":1800,"virtual_memory_GiB":16},
        "R39_guard_attribution":{"baseline_checkpoint":prior["last_checkpoint"],"upper_GPE_initial":a,"upper_GPE_rate_per_s":slope,"remaining_linear_estimate_s":remaining,
        "chosen_dt_s":h,"minimum_historical_dt_s":.0001,"precision_report_sha256":sha(work/"precision.json"),"guard_report_sha256":sha(work/"guard_trials.json")}}
    write(work/"extension_contract.json",contract)
    write(work/"launch_contract.json",{"checkpoint":prior["last_checkpoint"],"extension_contract_sha256":sha(work/"extension_contract.json"),
        "runner_sha256":sha(Path(__file__)),"model_sha256":sha(Path(__file__).with_name("recovery.py")),"acceptance":ACCEPT})
    shutil.copytree(parent/"history",work/"history")
    store,oldcp,payload=reopen(work,contract,prior["last_checkpoint"])
    main,upper,refined=(decode(payload[k]) for k in ("main","upper","refined"))
    assert payload["main"]==read(parent/"last_state.json")
    cumulative=payload["cumulative"]
    assert cumulative==prior["cumulative"]
    initial_segment=main
    oldstate=store.read_state(oldcp.retained_history_state_ids[0])
    previous=(oldcp,oldstate)
    pin=baseline();accepted=accepted_states(pin)
    c=DiagnosticAdaptive(parent);CURRENT_MODEL=c
    c.authorized_horizon=original["updated_limits"]["conservative_proposed_absolute_horizon_s"]
    tangent=min(r["tangent_min_s"] for r in prior["accepted"][-1]["nominal_steps"])
    outcomes=[];rejections=[];clock=main["state"]["clock_s"];time_start=time.monotonic()
    for _ in range(1):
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
            rejections.append({"clock_s":clock,"dt_s":h,"reason":str(exc),"observations":c.observations})
            break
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
        break
    replay=initial_segment
    for row in outcomes:
        replay,_=two_steps(c,replay,row["dt_s"],"nominal",2)
    assert encode(replay)==encode(main)
    c.observations=[];c.phase="upper:retained_endpoint"
    final_guard=c.properties(upper)["diagnostics"]["forcing_drift"]
    residual=(ACCEPT["parameter_drift"]-final_guard)/slope
    if outcomes:
        assert residual<.0001
    result={"status":"PASS_R39_BOUNDED_EXTENSION" if outcomes else "BLOCKED_R39_PHYSICAL_GUARD",
        "baseline_checkpoint":prior["last_checkpoint"],"last_checkpoint":str(previous[0].checkpoint_id),
        "clock_s":main["state"]["clock_s"],"new_extension_s":main["state"]["clock_s"]-clock,
        "accepted":outcomes,"rejected":rejections,"cumulative":cumulative,"upper_GPE_final":final_guard,
        "remaining_GPE_estimate_s":residual,"continuous_vs_restart_exact":True,
        "elapsed_wall_s":time.monotonic()-time_start,"ladder":[{"target_s":s,"status":"BLOCKED_UPPER_GPE_VALIDITY"} for s in (60,600,3600)],
        "CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","WORLD_HISTORY_advances":0,"M01":0}
    write(work/"last_state.json",encode(main))
    write(work/"regional_result.json",result)

if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
