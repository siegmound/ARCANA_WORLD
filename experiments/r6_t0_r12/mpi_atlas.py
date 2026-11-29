"""Rank-local cubed-sphere master registry, hanging restrictions and ghost transfer."""
from itertools import islice, product
import json
from pathlib import Path
import sys

import numpy as np
from mpi4py import MPI

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r9/g49"))
from metadata import Cell, contact, frame, hash_owner
from g48_geometry import basis

N=4
TOTAL=496
WIDTH=np.array([.5,.5,.25])


def cell_index(patch,index):
    i,j,k=index
    ordinal=((patch*N+i)*N+j)*N+k
    half=N//2
    if patch or i>=half:
        return ordinal+7*N*half**2
    before=(i*half+min(j,half))*N+k*(j<half)
    return ordinal+7*before


def cell_at(patch,index):
    lo=np.array([-1.,-1.,0.])+np.array(index)*WIDTH
    return Cell(patch,np.column_stack((lo,lo+WIDTH)))


def local_cells(begin,end):
    # Stream logical index tuples and instantiate only the owned cells.
    for p in range(6):
        for ijk in product(range(N),repeat=3):
            ordinal=cell_index(p,ijk)
            count=8 if p==0 and max(ijk[:2])<N//2 else 1
            if ordinal>=end or ordinal+count<=begin:
                continue
            c=cell_at(p,ijk)
            for i,c in enumerate(c.children() if count==8 else [c],ordinal):
                if begin<=i<end:
                    yield i,c


def keys(x):
    return [tuple(map(int,np.rint(p*1e12))) for p in x]


def parent_relation(key,degree,grid):
    x=np.asarray(key)*1e-12
    radial=np.linalg.norm(x)-1
    candidates=[]
    for patch in range(6):
        a,b,n=frame(patch)
        denom=x@n
        if denom<=0: continue
        logical=np.array([x@a/denom,x@b/denom,radial])
        q=(logical+[1,1,0])/WIDTH
        for index in product(*(sorted(set(np.floor([v-1e-9,v+1e-9]).astype(int))) for v in q)):
            if min(index)<0 or max(index)>=N: continue
            parent=cell_at(patch,index)
            subs = parent.children() if patch==0 and max(index[:2])<N//2 else [parent]
            for ordinal,c in enumerate(subs,cell_index(patch,index)):
                w=c.bounds[:,1]-c.bounds[:,0]
                u=(logical-c.bounds[:,0])/w
                if (np.all((u>=-5e-10)&(u<=1+5e-10)) and np.min(abs(u-np.round(u)))<5e-10
                        and np.max(abs(u*degree-np.round(u*degree)))>5e-10*degree):
                    candidates.append((-float(np.prod(w)),ordinal,c,u))
    if not candidates:
        return []
    _,_,c,u=min(candidates,key=lambda t:t[:2])
    natural=2*np.rint(u*64)/64-1
    return [(k,float(w)) for k,w in zip(keys(c.map(grid)[0]),basis(natural[None,:],degree)[0][0],strict=True) if w]


def unpack(data):
    yield from (item for rows in data for item in rows)


def exchange(comm, entries, owner, counters):
    send=[[] for _ in range(comm.size)]
    for row in entries:
        send[owner(row)].append(row)
    return contact(comm,send,counters)


def fetch(comm, ids, dictionary, owner, counters):
    request=exchange(comm,sorted(ids),owner,counters)
    reply=[[(key,dictionary[key]) for key in values] for values in request]
    return dict(unpack(contact(comm,reply,counters)))


def ids(comm, cells, degree, ends, counters):
    grid=list(product(np.linspace(-1,1,degree+1),repeat=3))
    k=len(grid)
    owner=lambda key:hash_owner(key,comm.size)
    indices={i:keys(c.map(grid)[0]) for i,c in cells}
    first={}
    for i,row in indices.items():
        for j,key in enumerate(row):
            first.setdefault(key,i*k+j)
    unique={}
    for key,ordinal in unpack(exchange(comm,first.items(),lambda row:owner(row[0]),counters)):
        unique[key]=min(ordinal,unique.get(key,ordinal))
    relations={key:parent_relation(key,degree,grid) for key in unique}
    pending=[(ordinal,key) for key,ordinal in unique.items() if not relations[key]]
    ordinal_owner=lambda row:int(np.searchsorted(ends,row[0]//k,side="right"))
    ordered=sorted(unpack(exchange(comm,pending,ordinal_owner,counters)))
    first_gid=comm.exscan(len(ordered)) or 0
    gids={key:{first_gid+i:1.} for i,(_,key) in enumerate(ordered)}
    loaded=dict(unpack(exchange(comm,gids.items(),lambda row:owner(row[0]),counters)))
    todo=set(unique)-set(loaded)
    rounds=0
    while comm.allreduce(len(todo)):
        if rounds>=4:
            raise ValueError("CONSTRAINT_CHAIN_DEPTH")
        deps={v for key in todo for v,_ in relations[key]}
        inputs=fetch(comm,deps,{key:loaded.get(key) for key in unique},owner,counters)
        ready={key:dict() for key in todo if all(inputs[v] is not None for v,_ in relations[key])}
        for key,row in ready.items():
            for parent,w in relations[key]:
                for gid,s in inputs[parent].items():
                    row[gid]=row.get(gid,0.)+w*s
            ready[key]={gid:x for gid,x in row.items() if x}
            if abs(sum(ready[key].values())-1)>1e-12:
                raise ValueError("CONSTRAINT_PARTITION")
        loaded.update(ready)
        todo.difference_update(ready)
        rounds+=1
    local=fetch(comm,first,loaded,owner,counters)
    partition=np.cumsum(comm.allgather(len(ordered)))
    return {i:[local[q] for q in pts] for i,pts in indices.items()},partition,rounds


def diagnostic(comm,output,source):
    end=(np.arange(1,comm.size+1)*TOTAL)//comm.size
    lo=0 if not comm.rank else int(end[comm.rank-1])
    hi=int(end[comm.rank])
    local=list(local_cells(lo,hi))
    if [v[0] for v in local]!=list(range(lo,hi)):
        raise ValueError("LOCAL_CELL_OWNERSHIP")
    counts={"serialized_out_bytes":0}
    u,du,round_u=ids(comm,local,2,end,counts)
    p,dp,round_p=ids(comm,local,1,end,counts)
    boundary={(i,s):p[i][s::2] for i,c in local for s in range(2) if c.bounds[2,s]==s}
    edge={gid for rows in boundary.values() for row in rows for gid in row}
    get_owner=lambda stops,gid:int(np.searchsorted(stops,gid,side="right"))
    own_edges=sorted(set(unpack(exchange(comm,edge,lambda key:get_owner(dp,key),counts))))
    begin=comm.exscan(len(own_edges)) or 0
    l=fetch(comm,edge,{g:i+begin for i,g in enumerate(own_edges)},lambda key:get_owner(dp,key),counts)
    dl=np.cumsum(comm.allgather(len(own_edges)))
    off=0
    for rows,parts in ((u,du),(p,dp),({k:[{l[i]:v for i,v in row.items()} for row in a] for k,a in boundary.items()},dl)):
        used={gid for rr in rows.values() for r in rr for gid in r}
        own_l=0 if not comm.rank else parts[comm.rank-1]
        own_h=parts[comm.rank]
        ghosts={g for g in used if not own_l<=g<own_h}
        got=fetch(comm,ghosts,{g:np.sin(g+.73) for g in range(own_l,own_h)},lambda g:get_owner(parts,g),counts)
        if set(got)!=ghosts or any(v!=np.sin(g+.73) for g,v in got.items()):
            raise ValueError("GHOST_EXCHANGE")
        off+=len(ghosts)
    with source.open() as ref, (output/f"atlas_rank_{comm.rank}.txt").open("x") as result:
        nv,npres,ntrace,ncells=map(int,next(ref).split())
        if (3*du[-1]+3,dp[-1],dl[-1],TOTAL)!=(nv,npres,ntrace,ncells):
            raise ValueError("ATLAS_LAYOUT")
        result.write(f"{nv} {npres} {ntrace} {len(local)}\n")
        ref=islice(ref,44*lo,44*hi)
        mismatch=0.
        for i,c in local:
            location=[c.patch,*c.bounds.ravel()]
            if list(map(float,next(ref).split()))!=location:
                raise ValueError("ATLAS_CELL_ORDER")
            result.write(" ".join(map(str,location))+"\n")
            rows=u[i]+[{g+nv:w for g,w in x.items()} for x in p[i]]
            for s in range(2):
                rows += [{l[g]+nv+npres:w for g,w in row.items()} for row in boundary.get((i,s),[{}]*4)]
            for expected in rows:
                row=next(ref).split()
                want={int(a):float(b) for a,b in zip(row[1::2],row[2::2],strict=True)}
                if set(want)!=set(expected):
                    raise ValueError(f"ATLAS_MASTER_KEYS {i}")
                mismatch=max(mismatch,max((abs(want[g]-expected[g]) for g in want),default=0.))
                fields=" ".join(f"{g} {v:.17g}" for g,v in sorted(expected.items()))
                result.write(f"{len(expected)} {fields}\n")
    peak=comm.reduce(len(local),op=MPI.MAX)
    error=comm.allreduce(mismatch,op=MPI.MAX)
    traffic=comm.reduce(counts["serialized_out_bytes"])
    ghosts=comm.reduce(off)
    if error>1e-12:
        raise ValueError("ATLAS_CONSTRAINTS")
    if comm.rank==0:
        (output/"report.json").write_text(json.dumps(dict(ranks=comm.size,max_cells_per_rank=peak,
            carrier_matrix_row_max_abs_delta=error,ghost_values_verified=ghosts,offrank_serialized_bytes=traffic,
            constraint_rounds=[round_u,round_p],no_root_topology_bootstrap=True,full_CXX_solve=False),indent=2)+"\n")


if __name__=="__main__":
    N=int(sys.argv[3])
    if N not in (2,4):
        raise ValueError("MESH_SCOPE")
    TOTAL=6*N**3+7*N*(N//2)**2
    WIDTH=np.array([2/N,2/N,1/N])
    diagnostic(MPI.COMM_WORLD,Path(sys.argv[1]),Path(sys.argv[2]))
