"""Route a refined static fixture and check its collapse to coarse outlet support."""
from pathlib import Path
import json
import sys

import fastscapelib as fs
import numpy as np


def route(spec):
    coarse=np.array(spec["raster"],float)
    fine=np.repeat(np.repeat(coarse,2,axis=0),2,axis=1)
    spacing=spec["spacing_m"]/2
    blocked=np.zeros_like(fine,dtype=bool)
    blocks=spec["source_blocks"]
    for row,column in blocks[-1]:
        blocked[row,column]=True
    outlets=[2*spec["outlet_row"]+1,2*spec["outlet_col"]]
    outlet=int(np.ravel_multi_index(tuple(outlets),fine.shape))
    grid=fs.RasterGrid(list(fine.shape),[spacing,spacing],[fs.NodeStatus.CORE]*4)
    graph=fs.FlowGraph(grid,[fs.PFloodSinkResolver(),fs.SingleFlowRouter()])
    graph.base_levels=[outlet]
    graph.mask=blocked
    graph.update_routes(fine.copy())
    receivers=graph.impl().receivers[:,0]
    resolved={}
    for node in range(fine.size):
        if blocked.flat[node]:
            continue
        path=[]
        j=node
        while j not in path and not blocked.flat[j]:
            path.append(j)
            dest=int(receivers[j])
            if dest==j:
                break
            j=dest
        if not path or path[-1]!=outlet:
            raise ValueError(f"REFINED_ROUTE_OPEN_OR_MASK:{node}")
        resolved[str(node)]=path
    routed=[]
    for group in blocks:
        for i,j in group:
            node=int(np.ravel_multi_index((i,j),fine.shape))
            routed.append(resolved[str(node)][-1] if not blocked[i,j] else None)
    if routed[-4:]!=[None]*4:
        raise ValueError("REFINED_UNKNOWN_LOST")
    coarse_outlet=(outlets[0]//2)*coarse.shape[1]+outlets[1]//2
    return dict(shape=list(fine.shape),routed=routed,coarse_outlet=coarse_outlet,
                fine_outlet=outlet,paths=resolved,spacing_m=spacing,blocked_nodes=np.flatnonzero(blocked.ravel()).tolist(),
                discharge=None,storage=None,physical_state_updated=False)


if __name__=="__main__":
    out,inp=map(Path,sys.argv[1:])
    result=route(json.loads(inp.read_text()))
    with out.open("x") as stream:
        json.dump(result,stream,indent=2,allow_nan=False)
        stream.write("\n")
