"""Directly compare all S5 restrictions and lifts with the G49 canonical rows."""
from pathlib import Path
import json
import sys

import numpy as np
from scipy import sparse as sp

from s5 import amr
from g48_sparse import restrictions


def main(output,s5,g49):
    cells=amr(4)
    u,umaps,_=restrictions(cells,2)
    p,pmaps,_=restrictions(cells,1)
    nv=3*u.shape[1]+3
    npres=p.shape[1]
    U=sp.load_npz(s5/"Q2_restriction.npz")
    P=sp.load_npz(s5/"Q1_restriction.npz")
    if max(np.max(abs((u-U).data),initial=0),np.max(abs((p-P).data),initial=0))>1e-12:
        raise ValueError("S5_RESTRICTION_REPLAY")
    L=sp.load_npz(s5/"trace_lift.npz").tocsr()
    with g49.open() as file:
        columns=list(map(int,next(file).split()))
        if columns!=[nv,npres,L.shape[1],len(cells)]:
            raise ValueError("OPERATOR_CANONICAL_INDEX")
        worst=np.zeros(3)
        support_difference=[0]*3
        rows=[0]*3
        j=0
        for cell,um,pm in zip(cells,umaps,pmaps,strict=True):
            if list(map(float,next(file).split()))!=[cell.patch,*cell.bounds.ravel()]:
                raise ValueError("CELL_ORDER")
            def compare(matrix, idx, shift, group):
                tokens=next(file).split()
                actual={int(a)-shift:float(b) for a,b in zip(tokens[1::2],tokens[2::2],strict=True)}
                if idx is None:
                    expected={}
                else:
                    expected={int(a):float(b) for a,b in zip(matrix[idx].indices,matrix[idx].data,strict=True)}
                worst[group]=max(worst[group],max((abs(actual.get(k,0.)-expected.get(k,0.)) for k in actual.keys()|expected.keys()),default=0.))
                support_difference[group]+=len({k for k,v in actual.items() if abs(v)>1e-12}^{k for k,v in expected.items() if abs(v)>1e-12})
                rows[group]+=1
            for idx in um:
                compare(U,idx,0,0)
            for idx in pm:
                compare(P,idx,nv,1)
            for s in range(2):
                for _ in range(4):
                    if cell.bounds[2,s]==s:
                        compare(L,j,nv+npres,2)
                        j+=1
                    else:
                        compare(L,None,nv+npres,2)
        if file.read() or j!=L.shape[0]:
            raise ValueError("CONSTRAINT_END")
    row=dict(groups=["Q2_restriction","Q1_restriction","trace_lift_including_empty_faces"],
             rows=rows,max_abs_delta=worst.tolist(),nontrivial_support_differences=support_difference,
             passed=bool(max(worst)<=1e-12 and not any(support_difference)))
    output.write_text(json.dumps(row,indent=2)+"\n")


if __name__=="__main__":
    main(*(Path(p) for p in sys.argv[1:]))
