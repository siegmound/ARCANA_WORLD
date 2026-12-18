"""NUMA-aware bounded memory-copy throughput measurements."""
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
import numpy as np
import os,sys,time,json
from pathlib import Path
CPUS=[]
def copy_worker(index):
    os.sched_setaffinity(0,{CPUS[index]})
    a=np.ones(4*1024*1024,dtype=np.float64);b=np.empty_like(a);b[:]=a
    start=time.monotonic()
    for _ in range(32):np.copyto(b,a)
    finish=time.monotonic()
    return start,finish,2*a.nbytes*32
def main(out):
    global CPUS
    cpus=sorted(os.sched_getaffinity(0))
    CPUS=sorted(cpus,key=lambda x:(x>=64,x%16,x//16))
    rows=[]
    for n in (1,2,4,8,16,32,64,128):
        if n>len(cpus):continue
        with ProcessPoolExecutor(max_workers=n,mp_context=mp.get_context("fork")) as pool:
            result=list(pool.map(copy_worker,range(n),chunksize=1))
        wall=max(x[1] for x in result)-min(x[0] for x in result)
        rows.append({"workers":n,"aggregate_copy_GB_s":sum(x[2] for x in result)/wall/1e9,"elapsed_s":wall,"array_bytes_per_worker":2*32*1024*1024,"placement":"first-touch after pinning, distinct physical cores then SMT"})
    Path(out).write_text(json.dumps(rows,indent=2)+"\n")
if __name__=="__main__":
    main(sys.argv[1])
