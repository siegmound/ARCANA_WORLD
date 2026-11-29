"""Export standalone sparse block matrices for the R13 PETSc experiment."""
from pathlib import Path
import json
import sys
import numpy as np
from scipy import sparse as sp

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from trace_norm import make_trace


def write(out, mat):
    a=sp.csr_matrix(mat)
    a.eliminate_zeros()
    a.sort_indices()
    with out.open("xb") as f:
        np.asarray([1211216,*a.shape,a.nnz],dtype=">i4").tofile(f)
        np.diff(a.indptr).astype(">i4").tofile(f)
        a.indices.astype(">i4").tofile(f)
        a.data.astype(">f8").tofile(f)


def run(out,s5):
    out.mkdir()
    A=sp.load_npz(s5/"operator.npz")
    l=json.loads((s5/"layout.json").read_text())
    nv=l["nv"]
    W=A[:nv,:nv]+sp.load_npz(s5/"velocity_mass.npz")
    W=(W+W.T)*.5
    write(out/"velocity",W)
    write(out/"nodal",W[:-3,:-3])
    write(out/"rotations",W[-3:,-3:])
    write(out/"pressure",sp.load_npz(s5/"pressure_mass.npz"))
    write(out/"gauge",sp.diags(np.asarray(A[-4:,:-4].power(2).sum(axis=1)).ravel()))
    def export(M,K,H,poles,coef):
        write(out/"trace_exact",H)
        write(out/"trace_mass",M)
        write(out/"trace_grad",K+M)
        for i,t in enumerate(poles):
            write(out/f"shift_{i}",K+(1+t)*M)
        np.savetxt(out/"rational_weights.txt",coef,fmt="%.17g")
    _,_,_,result=make_trace(s5,export=export)
    (out/"norm.json").write_text(json.dumps(result,indent=2)+"\n")


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
