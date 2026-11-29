"""Distributed ownership and canonical IDs for the frozen 496-cell atlas."""
from itertools import product
import hashlib
import json
from pathlib import Path
import pickle
import sys

import numpy as np
from mpi4py import MPI

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/"p1r2_g48_history_v1"))
from g48_geometry import Cell,frame

def cells(n):
    for patch in range(6):
        for i,j,k in product(range(n),repeat=3):
            lo=np.array([-1+2*i/n,-1+2*j/n,k/n])
            width=np.array([2/n,2/n,1/n])
            c=Cell(patch,np.column_stack((lo,lo+width)))
            yield from c.children() if patch==0 and i<n//2 and j<n//2 else (c,)

def available():
    from pathlib import Path
    for line in Path("/proc/self/smaps_rollup").read_text().splitlines():
        if line.startswith("Pss:"): return int(line.split()[1])
    raise ValueError("PSS")

def is_hanging(key,n,degree):
    x=np.array(key)/1e12
    radial=np.linalg.norm(x)-1
    for patch in range(6):
        a,b,z=frame(patch)
        d=x@z
        if d<=0: continue
        point=np.array([x@a/d,x@b/d,radial])
        origin=np.array([-1,-1,0])
        w=np.array([2/n,2/n,1/n])
        y=(point-origin)/w
        for ijk in product(*(sorted({int(np.floor(t-1e-9)),int(np.floor(t+1e-9))})
                             for t in y)):
            if min(ijk)<0 or max(ijk)>=n: continue
            lower=origin+ijk*w
            widths=w
            levels=([(lower+.5*w*np.array(bits),.5*w) for bits in product((0,1),repeat=3)]
                    if patch==0 and max(ijk[:2])<n//2 else [(lower,widths)])
            for lo,width in levels:
                u=(point-lo)/width
                if (np.all((u>=-5e-10)&(u<=1+5e-10)) and np.min(np.abs(u-np.round(u)))<5e-10
                        and np.max(np.abs(u*degree-np.round(u*degree)))>5e-10*degree):
                    return True
    return False

def contact(comm,data,counters):
    counters["serialized_out_bytes"]+=sum(len(pickle.dumps(part,protocol=5)) for i,part in
                                           enumerate(data) if i!=comm.rank)
    return comm.alltoall(data)

def hash_owner(key,p):
    return int.from_bytes(hashlib.blake2b(repr(key).encode(),digest_size=8).digest(),"little")%p

def ids(comm,local,degree,ends,counters):
    size=comm.size
    send=[{} for _ in range(size)]
    original=set()
    grid=list(product(np.linspace(-1.,1.,degree+1),repeat=3))
    k=len(grid)
    for i,c in local:
        points=c.map(grid)[0]
        for j,p in enumerate(points):
            key=tuple(int(v) for v in np.rint(p*1e12))
            original.add(key)
            slot=send[hash_owner(key,size)]
            slot[key]=min(i*k+j,slot.get(key,i*k+j))
    by_owner=contact(comm,send,counters)
    global_nodes={}
    subscribers={}
    for owner,source in enumerate(by_owner):
        for key,ordinal in source.items():
            global_nodes[key]=min(global_nodes.get(key,ordinal),ordinal)
            subscribers.setdefault(key,[]).append(owner)
    hanging={key for key in global_nodes if is_hanging(key,4,degree)}
    canonical=[[] for _ in range(size)]
    for key,ordinal in global_nodes.items():
        if key not in hanging:
            owner=int(np.searchsorted(ends,ordinal//k,side="right"))
            canonical[owner].append((ordinal,key))
    owned=sorted(entry for part in contact(comm,canonical,counters) for entry in part)
    offset=comm.exscan(len(owned)) or 0
    reverse=[[] for _ in range(size)]
    for i,(_,kkey) in enumerate(owned):
        reverse[hash_owner(kkey,size)].append((kkey,offset+i))
    reply=[{} for _ in range(size)]
    for part in contact(comm,reverse,counters):
        for key,gid in part:
            for target in subscribers[key]: reply[target][key]=gid
    for key in hanging:
        for target in subscribers[key]: reply[target][key]=-1
    visible={k:v for part in contact(comm,reply,counters) for k,v in part.items()}
    if set(visible)!=original: raise ValueError("COVERAGE")
    values=comm.gather([(ordinal,key,offset+i) for i,(ordinal,key) in enumerate(owned)],root=0)
    signature=None
    if comm.rank==0:
        flatten=[(ordinal,key,gid) for part in values for ordinal,key,gid in part]
        if sorted(flatten)!=flatten or [x[2] for x in flatten]!=list(range(len(flatten))):
            raise ValueError("CANONICAL_ORDER")
        signature=hashlib.sha256(json.dumps(flatten).encode()).hexdigest()
    return dict(nodes=comm.reduce(len(global_nodes)),masters=comm.reduce(len(owned)),
                peak_local_hashed_nodes=comm.reduce(len(global_nodes),op=MPI.MAX),
                signature=signature)

def main(out):
    comm=MPI.COMM_WORLD
    if comm.size not in (1,2,4,8): raise ValueError("RANK")
    end=(np.arange(1,comm.size+1)*496)//comm.size
    start=0 if not comm.rank else end[comm.rank-1]
    local=[(i,c) for i,c in enumerate(cells(4)) if start<=i<end[comm.rank]]
    counters={"serialized_out_bytes":0}
    seconds=MPI.Wtime()
    q1=ids(comm,local,1,end,counters)
    q2=ids(comm,local,2,end,counters)
    total=comm.reduce(counters["serialized_out_bytes"])
    pss=comm.reduce(available())
    peak=comm.reduce(len(local),op=MPI.MAX)
    if comm.rank==0:
        if [(q["nodes"],q["masters"]) for q in (q1,q2)]!=[(670,566),(4626,4226)]:
            raise ValueError(f"ATLAS_COUNTS {q1} {q2}")
        with out.open("x") as f:
            json.dump(dict(ranks=comm.size,Q1=q1,Q2=q2,aggregate_PSS_KiB=pss,max_local_cells=peak,
                           serialized_offrank_payload_bytes=total,seconds=MPI.Wtime()-seconds,
                           full_solver_integration=False),f,indent=2); f.write("\n")
if __name__=="__main__":
    main(Path(sys.argv[1]))
