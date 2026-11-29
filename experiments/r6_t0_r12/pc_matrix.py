"""Write a pinned distributed preconditioner for independent native matrix loading."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy import sparse as sp

from trace_norm import make_trace


def run(out,s5,separate=False):
    layout=json.loads((s5/"layout.json").read_text())
    nv=layout["nv"]
    A=sp.load_npz(s5/"operator.npz").tocsr()
    V=A[:nv,:nv]+sp.load_npz(s5/"velocity_mass.npz")
    V=(V+V.T)*.5
    p=sp.load_npz(s5/"pressure_mass.npz").diagonal()
    _,_,l,_=make_trace(s5)
    g=np.asarray(A[-4:,:-4].power(2).sum(axis=1)).ravel()
    if np.min(np.r_[p,l,g])<=0:
        raise ValueError("BLOCK_POSITIVE")
    v=(V[:nv-3,:nv-3],V[nv-3:,nv-3:]) if separate else (V,)
    P=sp.block_diag((*v,sp.diags(np.r_[p,l,g])),format="csr")
    P.eliminate_zeros()
    P.sort_indices()
    with out.open("xb") as f:
        np.asarray([1211216,*P.shape,P.nnz],dtype=">i4").tofile(f)
        np.diff(P.indptr).astype(">i4").tofile(f)
        P.indices.astype(">i4").tofile(f)
        P.data.astype(">f8").tofile(f)


if __name__=="__main__":
    run(*(Path(v) for v in sys.argv[1:3]),separate=sys.argv[3:]==['coarse'])
