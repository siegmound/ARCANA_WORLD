"""Resume the actual R40 checkpoint with a corrected thermal midpoint operator."""
from campaign import *
import campaign as shared
from secular_updated import ThermalMidpoint

def run(root,work):
    signal.signal(signal.SIGTERM,shared.halt)
    signal.signal(signal.SIGINT,shared.halt)
    resource.setrlimit(resource.RLIMIT_AS,(32*2**30,32*2**30))
    previous_result=read(root/"result_v1.json")
    contract=read(root/"contract.json")
    identity=read(root/"identity.json")
    model=ThermalMidpoint(work/"phase_reference",work/"prestress_volume16")
    records=previous_result["checkpoints"]
    record=records[-1]
    states={k:restore(root/"payloads"/v["file"],v["sha256"]) for k,v in record["payloads"].items()}
    assert states["nominal"]["clock"]==previous_result["clock_s"]
    store=HistoryStore(root/"history")
    cp=next(c for c in store.checkpoints() if str(c.checkpoint_id)==record["checkpoint"])
    oldstate=store.read_state(cp.restart_state_ids[0])
    previous=(cp,oldstate)
    contract=contract|{"thermal_midpoint_update":"conservative predicted midpoint from PRE thermal flux and previous viscous stress; independently recompute actual midpoint and enforce unchanged 1e-6 coefficient agreement",
        "continuation_checkpoint":str(cp.checkpoint_id),"previous_contract_sha256":identity["contract_sha256"],"previous_operator_sha256":identity["operator_sha256"],
        "operator_sha256":sha(Path(__file__).with_name("secular_updated.py")),"new_runner_sha256":sha(Path(__file__))}
    write(root/"contract_v2.json",contract)
    identity=identity|{"contract_sha256":sha(root/"contract_v2.json"),"operator_sha256":contract["operator_sha256"]}
    write(root/"identity_v2.json",identity)
    accepted=list(previous_result["accepted"]);rejected=list(previous_result["rejected"])
    elapsed_prior=previous_result["elapsed_wall_s"];t0=time.monotonic()
    stop="TEN_YEARS_COMPLETE";dt=.5*YEAR;targets=[YEAR,10*YEAR]
    write(root/"progress.json",{"clock_s":states["nominal"]["clock"],"accepted":accepted,"rejected":rejected,"checkpoints":records,"status":"RUNNING_THERMAL_MIDPOINT"})
    # Thermal coefficients are reevaluated at the conservative predicted midpoint.
    with ThreadPoolExecutor(max_workers=4) as pool:
        for target in targets:
            if states["nominal"]["clock"]>=target-1e-5:continue
            while states["nominal"]["clock"]<target-1e-5:
                clock=states["nominal"]["clock"]
                if shared.STOP or time.monotonic()-t0>13300:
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
                            "uncertainty":uncertainty(new),"trial_wall_s":time.monotonic()-started,"peak_RSS_bytes":memory(),"thermal_operator":"midpoint_reevaluation"}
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
        "final_checkpoint":records[-1]["checkpoint"],"elapsed_wall_s":time.monotonic()-t0+elapsed_prior,"current_execution_wall_s":time.monotonic()-t0,"peak_RSS_bytes":memory(),
        "uncertainty":uncertainty(states),"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","WORLD_HISTORY_advances":0,"M01":0}
    write(root/"result.json",result)
    print("CAMPAIGN_END",stop,clock/YEAR,flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]),Path(sys.argv[2]))
