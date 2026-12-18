"""Empirical fits and conditional computational projections from measured R39."""
from pathlib import Path
import csv
import json
import math
import statistics
import sys
import numpy as np
from scaling import write

def read(path):
    return json.loads(path.read_text())
def fit(rows, xkey, ykey, holdout):
    train=[r for r in rows if r.get("case",r.get("checkpoints")) not in holdout]
    test=[r for r in rows if r.get("case",r.get("checkpoints")) in holdout]
    x=np.array([r[xkey] for r in train],float);y=np.array([r[ykey] for r in train],float)
    xx=np.array([r[xkey] for r in test],float);yy=np.array([r[ykey] for r in test],float)
    scale=max(x);x=x/scale;xx=xx/scale
    models={}
    for name in ("linear","quadratic","power","exponential"):
        if name in ("linear","quadratic"):
            coeff=np.polyfit(x,y,1 if name=="linear" else 2)
            predicted=np.polyval(coeff,xx);training=np.polyval(coeff,x)
        else:
            func=np.log if name=="power" else lambda a:a
            coeff=np.polyfit(func(x),np.log(y),1)
            predicted=np.exp(np.polyval(coeff,func(xx)));training=np.exp(np.polyval(coeff,func(x)))
        models[name]={"coefficients":coeff.tolist(),"x_scale":float(scale),"train_relative_RMSE":float(np.sqrt(np.mean(((training-y)/y)**2))),
            "holdout_relative_RMSE":float(np.sqrt(np.mean(((predicted-yy)/yy)**2))),
            "holdout":[{"case":r.get("case",r.get("checkpoints")),"actual":float(v),"predicted":float(p),"relative_error":float(abs(p-v)/v)} for r,v,p in zip(test,yy,predicted)]}
    return models

def main(work):
    s=read(work/"scaling.json");rows=s["rows"]
    for row in rows:
        row["assembly_s"]=row["element_s"]+row["scatter_s"]
    holdout={"regional_1024","global_intermediate"}
    fits={k:fit(rows,"dof",k,holdout) for k in ("assembly_s","solve_s","csr_bytes","allocated_explicit_bytes")}
    hist=read(work/"history_scaling.json")
    fits["history"]={k:fit(hist["HistoryStore"],"checkpoints",k,{64}) for k in ("stored_bytes","query_s","restart_s")}
    temporal=read(work/"temporal_scaling.json")
    full=next(r for r in temporal if r["case"]=="global_SOURCE")
    measured=next(r for r in rows if r["case"]=="global_SOURCE")
    times=[x["wall_s"] for seg in full["segments"] for x in seg]
    time10=[x["wall_s"] for x in full["segments"][1]]
    time60=[x["wall_s"] for x in full["segments"][2] if x["dt_s"]==60.]
    memory=full["memory"]["peak_RSS_KiB"]*1024
    projections=[]
    # These are explicit computational schedules; no physical timestep
    # authority is inferred from the manufactured temporal contract.
    for year in (1,10,100):
        duration=year*31557600
        for label,dt,reject,step_cost,checkpoint_dt,overhead,storage_factor in (
            ("optimistic",60.,0.,float(np.percentile(time60,10)),3600.,1.,.25),
            ("nominal",10.,.1,statistics.median(time10),600.,1.5,1.),
            ("conservative",1.,4.,max(times),60.,3.,1.)):
            n=math.ceil(duration/dt);calls=math.ceil(n*(1+reject));checkpoints=math.ceil(duration/checkpoint_dt)+1
            runtime=(calls*step_cost*overhead+checkpoints*full["serialize_s"])
            projections.append({"years":year,"scenario":label,"assumed_dt_s":dt,"rejections_per_accepted_step":reject,
                "accepted_steps":n,"solver_invocations":calls,"checkpoint_interval_s":checkpoint_dt,"checkpoints":checkpoints,
                "runtime_s":runtime,"runtime_days":runtime/86400,"CPU_hours_one_rank":runtime/3600,"GPU_hours":0,
                "peak_memory_bytes":int(memory*overhead),"persistent_bytes":int(checkpoints*full["checkpoint_compressed_bytes"]*storage_factor),
                "event_and_audit_overhead_factor":overhead,"checkpoint_storage_factor":storage_factor,"marginal_step_s":step_cost,
                "scope":"conditional manufactured P1 computational schedule; no global physical authorization"})
    gpu=[]
    for device in (0,1):
        with (work/f"gpu{device}.csv").open() as f:
            values=list(csv.DictReader(f))
        for row in values:
            gate=max(float(row["normalized_max_error"]),float(row["conservation_max"]))<=1e-10
            gpu.append({"device":device,"precision":row["precision"],"kernel":int(row["kernel"]),"count":int(row["count"]),
                 "FP64_gate_pass":gate and row["precision"]=="FP64","max_error":float(row["normalized_max_error"]),
                 "conservation":float(row["conservation_max"]),"end_to_end_ms":float(row["e2e_ms"]),"speedup_single_core":float(row["speedup"])})
    assert all(r["FP64_gate_pass"] for r in gpu if r["precision"]=="FP64")
    parallel=[]
    for case in sorted({p["case"] for p in s["parallel"]}):
        rr=[p for p in s["parallel"] if p["case"]==case]
        base=rr[0]["element_s"]+rr[0]["scatter_s"]
        for p in rr:
            speedup=base/(p["element_s"]+p["scatter_s"])
            parallel.append({"case":case,"workers":p["workers"],"assembly_s":p["element_s"]+p["scatter_s"],"speedup":speedup,"efficiency":speedup/p["workers"]})
    weak=read(work/"weak_scaling.json")
    for p in weak:
        p["median_assembly_s"]=statistics.median(t["element_s"]+t["scatter_s"] for t in p["timings"])
    for p in weak:
        p["weak_efficiency"]=weak[0]["median_assembly_s"]/p["median_assembly_s"]
    write(work/"projections.json",{"fits":fits,"strong_scaling":parallel,"weak_scaling":weak,"projections":projections,"gpu":gpu,
        "global_physics":"OPEN","limitations":["Measured P1 manufactured tangent only; nonlinear layered physics and contact costs are unmeasured at full SOURCE.",
        "HistoryStore metadata growth is nonlinear in tested fixture range; indexed chunk catalog projection excludes unbounded JSON read-view history growth.",
        "Duration and rejection schedules are explicit sensitivity scenarios, not selected scientific timesteps.",
        "GPU hours zero in CPU architecture projection; GPU kernel speedup does not establish an end-to-end global solver speedup.",
        "Longer geological projections not supported by measured temporal model."]})
if __name__=="__main__":
    main(Path(sys.argv[1]))
