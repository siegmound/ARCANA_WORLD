"""Benchmark real R41 checkpoint branches, preserving the physical operator."""
from run_r41 import *
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import cProfile
import pstats
import io
import hashlib

MODEL=None
STATES=None

def setup(parent,r41):
    global MODEL,STATES
    MODEL=Centennial(parent/"phase_reference",parent/"prestress_volume16")
    previous=read(r41/"result.json")
    assert previous["final_checkpoint"]=="r6checkpoint_701bfb3ec87b77cb00bc996b637f5c805d4b187ebf0acd2a2edfb0bbc31c71ac"
    STATES={k:recover(r41/"payloads"/v["file"],v) for k,v in previous["checkpoints"][-1]["payloads"].items()}
    assert all(v["clock"]==1000*YEAR for v in STATES.values())

def digest(state):
    h=hashlib.sha256()
    for k in sorted(state):
        if k=="geo":
            for j in sorted(state[k]):
                x=state[k][j]
                for a in x if isinstance(x,tuple) else (x,):
                    a=np.asarray(a)
                    if a.dtype==np.longdouble:
                        # x86 extended precision padding is not numeric state.
                        h.update(np.ascontiguousarray(a).view(np.uint8).reshape(-1,16)[:,:10].tobytes())
                    else:h.update(a.tobytes())
        else:h.update(np.asarray(state[k]).tobytes())
    return h.hexdigest()

def one(job):
    mode,dt=job
    t=time.monotonic()
    state,report=MODEL.step(STATES[mode],dt,MODES[mode])
    return {"mode":mode,"dt_s":dt,"digest":digest(state),"wall_s":time.monotonic()-t,"rss_bytes":memory(),"equilibrium":report["equilibrium_relative"],"energy":report["energy_relative"]}

def pin(cpus):
    # Distribute jobs across physical cores, prioritizing distinct NUMA nodes.
    index=mp.current_process()._identity[-1]-1
    os.sched_setaffinity(0,{cpus[index%len(cpus)]})

def main(parent,r41,out):
    setup(parent,r41)
    cpus=sorted(os.sched_getaffinity(0))
    physical=sorted(cpus,key=lambda x:(x>=64,x%16,x//16))
    jobs=[(k,dt*YEAR) for k in MODES for dt in (50,25)]
    p=cProfile.Profile()
    p.enable();base=one(jobs[0]);p.disable()
    stream=io.StringIO();pstats.Stats(p,stream=stream).sort_stats("cumulative").print_stats(45)
    (out/"operator_profile.txt").write_text(stream.getvalue())
    rows=[];reference=None
    for count in (1,2,4,8,16,32,64,128):
        if count>len(cpus):continue
        start=time.monotonic()
        # Six independent jobs are the complete simultaneous physical workload.
        actual=min(count,len(jobs))
        affinity=physical[:count]
        with ProcessPoolExecutor(max_workers=actual,mp_context=mp.get_context("fork"),initializer=pin,initargs=(affinity,)) as pool:
            result=list(pool.map(one,jobs))
        d=[v["digest"] for v in result]
        if reference is None:reference=d
        assert d==reference and d[0]==base["digest"]
        row={"requested_logical_capacity":count,"active_workers":actual,"wall_s":time.monotonic()-start,"jobs":result,"parity":"PASS","affinity_policy":"distinct physical cores across NUMA"}
        rows.append(row);write(out/"scaling.json",rows)
        print("SCALING",count,actual,row["wall_s"],flush=True)
    # Benchmark inherited six-thread execution on the identical workload.
    start=time.monotonic()
    with ThreadPoolExecutor(max_workers=6) as pool:result=list(pool.map(one,jobs))
    assert [v["digest"] for v in result]==reference
    rows.append({"requested_logical_capacity":6,"active_workers":6,"wall_s":time.monotonic()-start,"jobs":result,"parity":"PASS","affinity_policy":"R41 threads"})
    write(out/"scaling.json",rows)
if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
