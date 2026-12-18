"""Independently replay every accepted R42 transition across sparse segments.

Parallelism is across immutable segment starts and rheological trajectories.
No new physical times or histories are generated. Each intermediate result
is compared with the original numerical value bits before continuation.
"""
from pathlib import Path
import os,json,time,multiprocessing as mp,sys,resource
from concurrent.futures import ProcessPoolExecutor,as_completed
from replay_msrs import bits_state
from msrs import load_original,minimal,reconstruct
from run_r41 import read,write,Centennial,step_twice,MODES
from thermal_corrected import ConservativeCentennial
from endpoint_projection import ProjectedCentennial
from native_return import install
from causal_archive import CausalArchive

MODEL=None;SOURCE_ROOT=None;ARCHIVE_ROOT=None;R41_ROOT=None;RESULT=None

def setup(parent,source,archive,r41,library,workers,threads):
    global MODEL,SOURCE_ROOT,ARCHIVE_ROOT,R41_ROOT,RESULT
    cpus=sorted(os.sched_getaffinity(0),key=lambda x:(x>=64,x//16,x%16))
    slot=(mp.current_process()._identity[-1]-1)%workers
    chosen=cpus[slot*threads:(slot+1)*threads]
    if chosen:os.sched_setaffinity(0,set(chosen))
    resource.setrlimit(resource.RLIMIT_AS,(16*2**30,16*2**30))
    MODEL=Centennial(parent/"phase_reference",parent/"prestress_volume16")
    SOURCE_ROOT=source;ARCHIVE_ROOT=archive;R41_ROOT=r41;RESULT=read(source/"result.json")
    install(library,threads)

def from_archive(row,mode,archive):
    identity=archive.query(RESULT["history_id"],RESULT["branch_id"],mode,row["clock_s"])
    assert identity["checkpoint"]==row["checkpoint"]
    key=identity["manifest"];state={}
    for name in ("u","v","stress","basal","heat","prestrain","ledger","clock"):
        state[name]=archive.read_field(key,name)
    state["clock"]=float(state["clock"])
    state["geo"]={name:archive.read_field(key,"geo/"+name) for name in ("b","sea","mass")}
    return reconstruct(state,MODEL.m.columns)

def segment(job):
    start_i,end_i,mode=job
    archive=CausalArchive(ARCHIVE_ROOT,readonly=True)
    from run_r41 import recover
    if start_i<0:
        ref=read(R41_ROOT/"result.json")["checkpoints"][-1]["payloads"][mode]
        initial=recover(R41_ROOT/"payloads"/ref["file"],ref)
        state=reconstruct(minimal(initial),MODEL.m.columns)
        assert bits_state(state)==bits_state(initial)
    else:
        row=RESULT["checkpoints"][start_i]
        state=from_archive(row,mode,archive)
        assert bits_state(state)==bits_state(load_original(SOURCE_ROOT/"chunks",row["payloads"][mode]["manifest"]))
    t=time.monotonic();records=[]
    for i in range(start_i+1,end_i+1):
        row=RESULT["accepted"][i]
        MODEL.__class__=ProjectedCentennial if row.get("endpoint_projected") else ConservativeCentennial if row.get("thermal_corrected") else Centennial
        state,reports=step_twice(MODEL,state,row["dt_s"],MODES[mode])
        expected=load_original(SOURCE_ROOT/"chunks",row["payloads"][mode]["manifest"])
        if bits_state(state)!=bits_state(expected):raise ValueError(f"replay mismatch {i} {mode}")
        records.append({"index":i,"checkpoint":row["checkpoint"],"mode":mode,"numeric_bits_exact":True,"operator":MODEL.__class__.__name__})
    archive.db.close()
    return {"start_index":start_i,"end_index":end_i,"mode":mode,"wall_s":time.monotonic()-t,"records":records}

def main(source,parent,archive,r41,library,plan,out):
    r=read(source/"result.json");p=read(plan)
    chosen=next(x for x in p["R42_Pareto"] if x["latency_bound_s"]==900)
    indices={v["checkpoint"]:i for i,v in enumerate(r["checkpoints"])}
    anchors=[-1]+[indices[x["checkpoint"]] for x in chosen["anchors"]]
    jobs=[(a,b,k) for a,b in zip(anchors,anchors[1:]) for k in MODES]
    # Longest segments first reduce the tail of the bounded campaign.
    jobs.sort(key=lambda x:x[1]-x[0],reverse=True)
    start=time.monotonic();rows=[];workers=12;threads=4
    with ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context("fork"),initializer=setup,initargs=(parent,source,archive,r41,library,workers,threads)) as pool:
        futures=[pool.submit(segment,job) for job in jobs]
        for f in as_completed(futures):
            record=f.result();rows.append(record)
            write(out,{"verdict":"RUNNING","segments":rows,"completed_transitions":sum(len(x["records"]) for x in rows),"elapsed_s":time.monotonic()-start})
            print("SEGMENT",record["start_index"],record["end_index"],record["mode"],"wall",record["wall_s"],flush=True)
    coverage={(v["index"],v["mode"]) for row in rows for v in row["records"]}
    assert coverage=={(i,k) for i in range(len(r["accepted"])) for k in MODES}
    write(out,{"verdict":"PASS_ALL_ACCEPTED_TRANSITIONS","segments":rows,"completed_transitions":len(coverage),"selected_R42_anchors":len(anchors)-1,"elapsed_s":time.monotonic()-start,"max_workers":workers,"threads_per_worker":threads,"new_physical_states":0})
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
