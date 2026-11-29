"""Reconstruct and export S5 operators in a separate evidence root."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy import sparse as sp

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r6"))
from r6env import Executor
from amr import amr
from manufactured import local
from g48_sparse import reduced


def assemble(base):
    cells=amr(base)
    with Executor(local,16,3*len(cells),seconds=200) as pool:
        d=reduced(cells,16,pool)
    J=sp.vstack((d["B"],d["Dc"]),format="csr")
    G=sp.block_diag((d["M"][-3:],sp.csr_matrix(d["pint"][None,:]),
                     sp.csr_matrix((0,d["nl"]))),format="csr")
    K=sp.bmat([[d["A"],J.T],[J,None]],format="csr")
    A=sp.bmat([[K,G.T],[G,None]],format="csr")
    return A,np.r_[d["F"],np.zeros(J.shape[0]+4)],d


def main(out, base):
    A,b,d=assemble(base)
    out.mkdir()
    for n,v in (("operator",A),("pressure_mass",d["Mp"]),("trace_L2_mass",d["Ml"]),
                ("velocity_mass",d["M"]),("Q2_restriction",d["C"]),
                ("Q1_restriction",d["Cp"]),("trace_lift",d["Lift"])):
        sp.save_npz(out/(n+".npz"),v)
    np.save(out/"rhs.npy",b)
    (out/"layout.json").write_text(json.dumps({k:int(d[k]) for k in ("nv","npres","nl")})+"\n")

if __name__=="__main__":
    main(Path(sys.argv[1]),int(sys.argv[2]))
