"""Measured temporal-retention policy and conditional 21/210 Ma cost envelope."""
from pathlib import Path
import csv,json,math,statistics,sys,collections
import numpy as np
from codec_probe import manifest
from msrs import field
from run_r41 import read,write

def select_anchors(costs,mandatory,latency):
    """Minimum anchor count on actual accepted-step cost, with mandatory boundaries."""
    n=len(costs);cumulative=np.cumsum([0.]+costs)
    required=set(mandatory)|{0,n-1}
    best=[math.inf]*n;previous=[None]*n;best[0]=1
    for j in range(1,n):
        for i in range(j):
            if cumulative[j+1]-cumulative[i+1]>latency or any(i<k<j for k in required):continue
            if best[i]+1<best[j]:best[j]=best[i]+1;previous[j]=i
    if not math.isfinite(best[-1]):return None
    result=[n-1]
    while result[-1]!=0:result.append(previous[result[-1]])
    return list(reversed(result))

def main(source,work,custody_bytes):
    r=read(source/"result.json");chunks=source/"chunks";rows=r["accepted"];checkpoints=r["checkpoints"]
    # Independent full-anchor size comes from actual direct shuffle measurements.
    full=collections.defaultdict(int);minimum=collections.defaultdict(int)
    keep={"u","v","stress","basal","heat","prestrain","ledger","clock","geo/b","geo/sea","geo/mass"}
    for x in csv.DictReader((work/"codec_benchmark.csv").open()):
        if x["codec"]=="shuffle" and x["level"]=="6":
            key=x["checkpoint"];full[key]+=int(x["packed_bytes"])
            if x["field"] in keep and x["field"]!="prestrain":minimum[key]+=int(x["packed_bytes"])
    full_bytes=int(statistics.median(full.values()));msrs_bytes=int(statistics.median(minimum.values()))
    costs=[x["trial_wall_s"]+x["checkpoint_wall_s"] for x in rows]
    mandatory={0,len(rows)-1}
    for i,x in enumerate(rows):
        if i and (x.get("thermal_corrected"),x.get("endpoint_projected"))!=(rows[i-1].get("thermal_corrected"),rows[i-1].get("endpoint_projected")):mandatory.update((i-1,i))
        if abs(x["clock_s"]/31557600-10000)<1e-8:mandatory.add(i)
    pareto=[]
    for latency in (300,900,1800,3600,7200,14400):
        chosen=select_anchors(costs,mandatory,latency)
        if chosen is None:continue
        worst=max(sum(costs[a+1:b+1]) for a,b in zip(chosen,chosen[1:]))
        pareto.append({"latency_bound_s":latency,"anchor_count":len(chosen),"worst_conservative_replay_s":worst,"independent_full_anchor_bytes":len(chosen)*full_bytes,"candidate_MSRS_bytes":len(chosen)*msrs_bytes,"anchors":[{"checkpoint":checkpoints[i]["checkpoint"],"clock_s":checkpoints[i]["clock_s"],"mandatory":i in mandatory} for i in chosen]})
    # Compact causal step log and observed basic state summaries; no new
    # state is interpolated, and physical step accuracy is unchanged.
    path=work/"historical_step_log.jsonl";sizes=[];windows=collections.defaultdict(list)
    with path.open("w") as stream:
        for i,row in enumerate(checkpoints):
            report=rows[i];states={}
            for mode,ref in row["payloads"].items():
                m=manifest(chunks,ref["manifest"])
                mass=field(chunks,m["geo/mass"]);ledger=field(chunks,m["ledger"]);heat=field(chunks,m["heat"])
                z=field(chunks,m["geo/z"]);a=field(chunks,m["geo/a"]);b=field(chunks,m["geo/b"])
                states[mode]={"manifest_sha256":ref["manifest"],"mass_kg":np.asarray(mass,float).tolist(),"cumulative_work_J":ledger.tolist(),"layer_heat_J":np.sum(heat,axis=0).tolist(),"surface_radius_range_m":[float(z.min()),float(z.max())],"crust_thickness_range_m":[float((z-a).min()),float((z-a).max())],"mantle_thickness_range_m":[float((a-b).min()),float((a-b).max())],"phase_margin_K":report["branches"][mode][-1]["final_vertical_phase_margin_K"]}
            record={"authority":"EXACT_ACCEPTED_STATE_SUMMARY","checkpoint":row["checkpoint"],"parent_checkpoint":checkpoints[i-1]["checkpoint"] if i else read(source/"contract_v1.json")["parent_checkpoint"],"clock_s":row["clock_s"],"dt_s":report["dt_s"],"operator":"projected" if report.get("endpoint_projected") else "thermal_discrete_gradient" if report.get("thermal_corrected") else "R41_operator","local_error":report["local_error"],"uncertainty":report["uncertainty"],"states":states}
            text=json.dumps(record,separators=(",",":"),allow_nan=False);stream.write(text+"\n");sizes.append(len(text.encode())+1)
            windows[int(row["clock_s"]/31557600//5000)].append(record)
    summaries=[]
    for window,records in sorted(windows.items()):
        extrema={}
        for mode in records[0]["states"]:
            values=[record["states"][mode] for record in records]
            extrema[mode]={field:[min(v[field][0] for v in values),max(v[field][1] for v in values)] for field in ("surface_radius_range_m","crust_thickness_range_m","mantle_thickness_range_m")}
            extrema[mode]["phase_margin_range_K"]=[min(v["phase_margin_K"] for v in values),max(v["phase_margin_K"] for v in values)]
        summaries.append({"window_years":[5000*window,5000*(window+1)],"authority":"OBSERVED_ACCEPTED_STATE_AGGREGATE","observations":len(records),"observed_first_clock_s":records[0]["clock_s"],"observed_last_clock_s":records[-1]["clock_s"],"first_checkpoint":records[0]["checkpoint"],"last_checkpoint":records[-1]["checkpoint"],"branch_last_basic_state":records[-1]["states"],"branch_observed_extrema":extrema,"intermediate_exact_state":"REPLAY_REQUIRED","unbound_future_layers":"UNKNOWN"})
    write(work/"coarse_history.json",summaries)
    rate=read(source.parent/"projections.json")["wall_s_per_year"];years=r["clock_s"]/31557600-1000;steps_per_year=len(rows)/years
    metadata_per_step=statistics.mean(sizes)
    # Reserve actual custody, candidate archive overhead separately from future
    # storage. Display both a 300 GB archive envelope and the hard 500 GB cap.
    estimates=[]
    for horizon in (21_000_000,210_000_000):
        span=horizon-r["clock_s"]/31557600
        summaries_bytes=math.ceil(span*steps_per_year)*metadata_per_step
        for archive_budget in (300e9,500e9):
            available=max(0,archive_budget-custody_bytes-summaries_bytes)
            for interval in (10000,50000,100000,500000,1000000,2000000):
                for event_density in (0,1,10):
                    count=math.ceil(span/interval)+1+math.ceil(span/1e6*event_density)
                    storage=count*msrs_bytes
                    estimates.append({"horizon_years":horizon,"archive_budget_bytes":int(archive_budget),"quiet_interval_years":interval,"event_anchors_per_Ma_scenario":event_density,"anchors":count,"candidate_msrs_anchor_bytes":msrs_bytes,"anchor_storage_bytes":storage,"step_summary_bytes":int(summaries_bytes),"existing_custody_bytes":custody_bytes,"available_anchor_bytes":int(available),"within_archive_budget":storage<=available,"conditional_replay_s":interval*rate,"single_execution_replay_possible":interval*rate<=14400,"conditional_physics_wall_days":span*rate/86400})
    write(work/"storage_plan.json",{"measured_full_anchor_bytes":full_bytes,"measured_MSRS_candidate_anchor_bytes":msrs_bytes,"measured_mean_step_summary_bytes":metadata_per_step,"measured_accepted_steps_per_year":steps_per_year,"measured_R42_wall_seconds_per_year":rate,"existing_custody_bytes":custody_bytes,"R42_mandatory_anchors":sorted(mandatory),"R42_Pareto":pareto,"projections":estimates,"policy":{"quiet_intervals":"retain low-frequency exact anchors and actual compact basic state summaries, not fabricated intermediate states","mandatory":"forcing, operator, topology, physical event or material validity transition; initial and last exact state","latest_restart":"exact physical state always retained; no coarsening of accepted solver timesteps for storage","query":"intermediate time without exact reference requires replay; if conditional replay exceeds a single four-hour budget return UNKNOWN or a bounded reconstruction plan","cap":"500 GB is hard total campaign disk, measured existing custody included; future subsystem inventory and temporary storage consume additional headroom","future_event_density":"explicit scenarios only, not a physical prediction"}})
if __name__=="__main__":main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
