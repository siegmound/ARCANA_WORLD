"""Profile a single actual R44-state trial without creating physical history."""
import argparse,cProfile,json,pstats,time
from pathlib import Path
from run_r41 import read,write,MODES,YEAR
from run_r44 import unpack
from restart_writer import RestartWriter
from guard_audit import paths
from native_return import install
from extended_kernel import load
from endpoint_projection import ProjectedCentennial
from zero_increment_endpoint import ZeroIncrementProjectedCentennial
import zero_increment_endpoint as endpoint
from replay_msrs import bits_state

def main(args):
    r=read(args.root/"result.json")
    assert r["status"]!="RUNNING"
    writer=RestartWriter(args.root/"archive",readonly=True)
    state=unpack(writer,r["final_checkpoint"],args.mode);writer.close()
    r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    r42,_=paths("R42","R6_T0_P1R42_20261218_NEW01","r42-fair.tar.zst")
    install(r42/"return_kernel.so",args.threads)
    if args.operator=="R44":
        endpoint.reference=load(args.extended,args.threads)
        model=ZeroIncrementProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    else:model=ProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
    dt=min(r["next_guard_s"]-r["clock_s"],args.years*YEAR)
    assert dt>0
    prof=cProfile.Profile();start=time.monotonic();error=None;report=None;actual=None
    try:actual,report=prof.runcall(model.step,state,dt,MODES[args.mode])
    except Exception as exc:error=str(exc)
    elapsed=time.monotonic()-start
    stats=pstats.Stats(prof)
    entries=[]
    for (filename,line,name),(primitive,calls,own,total,callers) in stats.stats.items():
        entries.append({"file":Path(filename).name,"line":line,"function":name,"calls":calls,"exclusive_s":own,"inclusive_s":total})
    entries.sort(key=lambda x:x["inclusive_s"],reverse=True)
    write(args.out,{"scope":"diagnostic trial; no new accepted history","checkpoint":r["final_checkpoint"],"mode":args.mode,"operator":args.operator,"threads":args.threads,"dt_s":dt,"wall_s":elapsed,"error":error,"report":report,"numeric_hashes":bits_state(actual) if actual is not None else None,"profile":entries[:100]})
    with args.out.with_suffix(".txt").open("w") as stream:pstats.Stats(prof,stream=stream).strip_dirs().sort_stats("cumulative").print_stats(50)
    print("PROFILE",args.operator,args.threads,elapsed,error,flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("root",type=Path);p.add_argument("extended",type=Path);p.add_argument("out",type=Path)
    p.add_argument("--operator",choices=("R44","R42"),default="R44")
    p.add_argument("--threads",type=int,default=8);p.add_argument("--mode",choices=MODES,default="nominal")
    p.add_argument("--years",type=float,default=1000)
    main(p.parse_args())
