"""Rank-local saddle action used to validate an ownership and scatter interface."""
from local import Executor, Task
from setup import Path, save
from g48_sparse import item, make_mesh, reduced, action
import sys
import numpy as np


def partitioned(d, state, ranks):
    nv,npres=d["nv"],d["npres"]
    u,p,lam=state[:nv],state[nv:nv+npres],state[nv+npres:]
    discontinuous=d["Lift"]@lam
    owners=[i%ranks for i in range(len(d["cell_data"]))]
    contributions=[]
    for rank in range(ranks):
        node=np.zeros(nv)
        pressure=np.zeros(npres)
        normal=np.zeros(d["D"].shape[0])
        for i,(E,Ep,A,B) in enumerate(d["cell_data"]):
            if owners[i]==rank:
                local=E@u
                node+=E.T@(A@local+B.T@(Ep@p))
                pressure+=Ep.T@(B@local)
        for i,(E,D,*_) in enumerate(d["face_data"]):
            if owners[d["faces"][i][0]]==rank:
                face=slice(4*i,4*i+4)
                node+=E.T@(D.T@discontinuous[face])
                normal[face]=D@(E@u)
        contributions.append(np.r_[node,pressure,d["Lift"].T@normal])
    return sum(contributions), [owners.count(rank) for rank in range(ranks)]


if __name__=="__main__":
    d=None
    cells=make_mesh(20)
    with Executor(item,4,60) as executor:
        d=reduced(cells,16,executor)
    vector=np.sin(np.arange(d["nv"]+d["npres"]+d["nl"])+.71)
    expected=action(d,vector)
    rows=[]
    for ranks in (1,2,4,8):
        actual,ownership=partitioned(d,vector,ranks)
        error=np.linalg.norm(actual-expected)/max(np.linalg.norm(expected),1)
        rows.append({"logical_partitions":ranks,"owned_cells":ownership,"relative_error":error,
                     "pass":bool(error<=1e-10),"MPI":False})
    save(Path(sys.argv[1]),rows)
