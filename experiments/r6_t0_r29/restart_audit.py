"""Verify direct initiator observations and corrected checkpoint parity."""
import math
from pathlib import Path
import struct
import sys

import numpy as np

from baseline import HERE,PARENT,R27,read,sha,write

sys.path.insert(0,str(HERE.parent/"r6_t0_r28"))
from diabatic_audit import observations
from exo_compare import difference,equivalence,restart,scalar,record_io
from exo_audit import compare


def wetness(path):
    data=list(struct.iter_unpack("<5i6d",path.read_bytes()))
    if len(data)!=4096:
        raise ValueError("Unexpected wetness trace coverage")
    before,after=data[::2],data[1::2]
    all_before,all_after=np.array(before),np.array(after)
    if not (all(r[:2]==(23200,i+1) and r[2:5]==(0,1,1) and
                s[:2]==r[:2] and s[2:5]==(1,1,1) and r[6:]==s[6:]
                for i,(r,s) in enumerate(zip(before,after,strict=True)))
            and np.isfinite(all_before).all() and np.isfinite(all_after).all()):
        raise ValueError("Native wetness phase/schema mismatch")
    return all_before[:,5:],all_after[:,5:]


def attribution(work):
    model=work/"exo_attribution/model"
    control=R27/"work/exo_resumed_control/model"
    parity=equivalence(control,model)
    ck=restart(model/"plasim_restart")
    io=record_io(model/"r26_reads.bin",ck)
    before,after=wetness(model/"r26_r29_wetness.bin")
    c=before[:,0]
    v=after[:,0]
    confirmed=bool(all(parity.values()) and not io["mismatched_names"]
          and np.array_equal(c,np.frombuffer(ck["drhs"],dtype="<f8")) and np.all(c==1)
          and np.all(before[:,1]==0) and np.all(before[:,2]<=0)
          and np.all(before[:,3]==0) and np.all(v==0))
    return {"confirmed":confirmed,"typed_restart":io,"control_equivalence":parity,
            "window":[23200,23201],"owner":"external aquaplanet, 2048 wet grid points",
            "before_wetness_range":[c.min(),c.max()],"after_wetness_range":[v.min(),v.max()],
            "native_assignment":"landini limitwater restart soil-water loop","trace_sha256":sha(model/"r26_r29_wetness.bin"),
            "flags":{"nrestart":1,"naqua":1},"source":read(work/"exo_build_attribution/identity.json")}


def corrected(work):
    models={a:{v:work/f"exo_{a}_{v}/model" for v in ("control","traced")}
            for a in ("continuous","split","resumed")}
    equality={arm:equivalence(m["control"],m["traced"]) for arm,m in models.items()}
    lineage={v:sha(models["split"][v]/"plasim_status")==sha(models["resumed"][v]/"plasim_restart")
             for v in ("traced","control")}
    if not all(lineage.values()):
        raise ValueError("Corrected split checkpoint lineage drift")
    result={"control_equivalence":equality,"checkpoint_lineage":lineage,"annual":"UNQUALIFIED",
            "whole_system_budgets":"UNBOUNDED","historical_segmented":"FAIL","R27_segmented":"FAIL",
            "identity":read(work/"exo_build_corrected/identity.json")}
    if not all(all(e.values()) for e in equality.values()):
        return result|{"verdict":"BLOCKED_INSTRUMENTATION_INEQUIVALENCE"}
    phases={}
    for arm,m in models.items():
        path=m["traced"]
        inp,out=(restart(path/name) for name in ("plasim_restart","plasim_status"))
        phases[arm]={"read":record_io(path/"r26_reads.bin",inp),"write":record_io(path/"r26_writes.bin",out),
            "clock":[scalar(inp,"nstep"),scalar(out,"nstep")]}
        if phases[arm]["read"]["mismatched_names"] or phases[arm]["write"]["mismatched_names"]:
            raise ValueError("Restart payload differs from typed I/O observation")
    before,after=wetness(models["resumed"]["traced"]/"r26_r29_wetness.bin")
    if not (np.all(before[:,1]==0) and np.all(before[:,0]==1) and np.array_equal(before,after)):
        raise ValueError("Corrected wet branch did not preserve restored drhs")
    endpoints={role:restart(models[role]["traced"]/"plasim_status") for role in ("continuous","resumed")}
    verdict=compare(endpoints["continuous"],endpoints["resumed"],1e-10,1e-14)
    failed=[name for name,c in verdict.items() if not c["pass"]]
    trace={a:observations(models[a]["traced"]/"r26_r28_diabatic.bin") for a in ("continuous","resumed")}
    ca,rb=trace["continuous"],trace["resumed"]
    traces={}
    for tag in ca:
        pairs={}
        for name,(dims,raw) in ca[tag][2].items():
            such_dims,other=rb[tag][2][name]
            if dims!=such_dims:
                raise ValueError("Native R28 schema support drift")
            if np.isfinite(np.frombuffer(raw,"<f8")).all() and np.isfinite(np.frombuffer(other,"<f8")).all():
                pairs[name]=difference(raw,other)
        traces[tag]=pairs
    # Compare diagnostically stale variables only after their first writer.
    comparable={"before_gridpointd":("drhs","dsst","ysst","xiced","xsnow","dicec"),
                "before_flux":("drhs","dp","dq","dt","du","dv","dz0"),
                "after_flux":("drhs","devap","dlhfl","dtdt","dqdt"),"after_rain":("dprl","dprc","dtdt","dqdt"),
                "after_ice":("xiced","xsnow","ysst"),"after_sea":("dt","dq","drhs")}
    first=next(({"phase":tag,"fields":[k for k in keys if k in traces[tag] and traces[tag][k]["rel_l2"]>1e-10]}
                 for tag,keys in comparable.items() if any(k in traces[tag] and traces[tag][k]["rel_l2"]>1e-10 for k in keys)),None)
    return result|{"verdict":"FAIL_SEGMENTED_R29" if failed else "PASS_SHORT_WINDOW_ONLY",
      "threshold":1e-10,"typed_lifecycle":phases,"endpoint_records":verdict,"failed_records":failed,
      "matched_checkpoint_preserves_drhs":True,"first_comparable_remaining":first,"trace_comparisons":traces,
      "cold_and_mixed":"See independent native fixture admission. This result is an aquaplanet diagnostic."}


if __name__=="__main__":
    action=sys.argv[1]
    work,target=map(Path,sys.argv[2:])
    write(target,(attribution if action=="attribution" else corrected)(work))
