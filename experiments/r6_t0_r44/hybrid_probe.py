"""Whole/half qualification of the native/extended projection dispatch."""
from pathlib import Path
import sys,time
import numpy as np
from run_r41 import read,write,MODES,compare,ACCEPT
from run_r44 import unpack,execute_trials,validate_reports,postflight,signed_faces
from restart_writer import RestartWriter
from guard_audit import paths
from zero_increment_endpoint import ZeroIncrementProjectedCentennial
from hybrid_endpoint import HybridProjectedCentennial
import run_r44

def main(root,extended,out):
    r=read(root/"result.json");assert r["status"]!="RUNNING"
    writer=RestartWriter(root/"archive",readonly=True);states={k:unpack(writer,r["final_checkpoint"],k) for k in MODES};writer.close()
    r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    r42,_=paths("R42","R6_T0_P1R42_20261218_NEW01","r42-fair.tar.zst")
    h=r["next_guard_s"]-r["clock_s"]
    run_r44.EXTENDED_LIBRARY=extended
    results={};values={}
    for name,cls in (("current",ZeroIncrementProjectedCentennial),("hybrid",HybridProjectedCentennial)):
        model=cls(r40/"phase_reference",r40/"prestress_volume16")
        start=time.monotonic();rows=execute_trials(model,states,r42/"return_kernel.so",h)
        errors={f"{k}/{tag}":error for (k,tag),actual,report,error,elapsed in rows if error}
        actual={key:(state,report) for key,state,report,error,elapsed in rows if not error}
        refined={}
        if not errors:
            for k in MODES:
                validate_reports([actual[k,"whole"][1],*actual[k,"half"][1]])
                refined[k]=compare(states[k],actual[k,"whole"][0],actual[k,"half"][0])
                q=refined[k]
                assert q["geometry_area_relative"]<=ACCEPT["geometry_area"] and q["stress_increment_relative"]<=ACCEPT["stress_increment"] and q["displacement_increment_relative"]<=ACCEPT["displacement_increment"]
            values[name]={k:actual[k,"half"][0] for k in MODES}
        results[name]={"wall_s":time.monotonic()-start,"errors":errors,"refinement":refined,"projection_reports":{f"{k}/{tag}":[x["endpoint_projection"] for x in report] if isinstance(report,list) else [report["endpoint_projection"]] for (k,tag),(state,report) in actual.items()}}
        print("HYBRID",name,results[name]["wall_s"],errors,flush=True)
    parity={}
    if len(values)==2:
        for k in MODES:
            parity[k]=compare(states[k],values["current"][k],values["hybrid"][k])
            q=parity[k]
            assert q["geometry_area_relative"]<=ACCEPT["geometry_area"] and q["stress_increment_relative"]<=ACCEPT["stress_increment"] and q["displacement_increment_relative"]<=ACCEPT["displacement_increment"]
    result={"scope":"uncommitted actual-state whole/half diagnostic only","checkpoint":r["final_checkpoint"],"dt_s":h,"results":results,"comparison":parity,"verdict":"PASS_HYBRID_NUMERICAL_GATE" if len(values)==2 else "FAIL_HYBRID_CANDIDATE"}
    write(out,result);print(result["verdict"],flush=True)
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
