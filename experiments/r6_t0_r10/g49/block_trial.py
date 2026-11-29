"""Try a stronger SPD preconditioner on the frozen shared-assembly matrix."""
import json
from pathlib import Path
import sys
import time

import numpy as np
from scipy.linalg import cho_factor, cho_solve
from scipy.sparse import bmat, csr_matrix, eye
from scipy.sparse.csgraph import reverse_cuthill_mckee
from scipy.sparse.linalg import LinearOperator, minres, spilu, spsolve_triangular

from audit import components, petsc, physical


def run(matrix, oracle, out):
    start = time.monotonic()
    pin = json.loads(Path(__file__).with_name("block_pin.json").read_text())
    A,b = petsc(matrix)
    expected = np.load(oracle/"4_state.npy")
    _,_,modes = physical([],expected)
    nq,nv = 12678,12681
    dim = A.shape[0]
    T = bmat([[eye(nq),csr_matrix(modes[:nq]),None],[None,eye(3),None],
              [None,None,eye(dim-nv)]],format="csr")
    H = T.T @ A @ T
    H = (H+H.T)*.5
    rhs = T.T @ b
    nodal = H[:nq,:nq].tocsr()
    permutation = reverse_cuthill_mckee(nodal,symmetric_mode=True)
    shift = pin["ILU"]["shift_relative_to_velocity_diagonal_max"]*nodal.diagonal().max()
    factor = spilu((nodal[permutation][:,permutation]+shift*eye(nq)).tocsc(),
                   permc_spec="NATURAL",diag_pivot_thresh=0.,drop_tol=pin["ILU"]["drop_tol"],
                   fill_factor=pin["ILU"]["fill_factor"],options={"SymmetricMode":True,"Equil":False})
    if not all(np.array_equal(p,np.arange(nq)) for p in (factor.perm_r,factor.perm_c)):
        raise ValueError("ILU_PERMUTATION")
    D = factor.U.diagonal()
    if np.any(D<=0):
        raise ValueError("ILU_NONPOSITIVE_PIVOT")
    L = factor.L.tocsr()
    LT = L.T.tocsc()
    rotations = cho_factor(H[nq:nv,nq:nv].toarray())
    G = H[nv:-4,:nv]
    d = H.diagonal()[:nv]
    gram = (G.multiply(1/d) @ G.T).toarray()
    gramsym = (gram+gram.T)*.5
    schur = cho_factor(gramsym)
    global_rows = H[-4:,:-4]
    gauge_energy = np.asarray(global_rows.power(2).sum(axis=1)).ravel()
    if np.any(gauge_energy<=0):
        raise ValueError("GAUGE_ENERGY")
    def precon(x):
        nodal_out = spsolve_triangular(L,x[:nq][permutation],lower=True,unit_diagonal=True)/D
        nodal_out = spsolve_triangular(LT,nodal_out,lower=False,unit_diagonal=True)
        y = np.empty_like(x)
        y[permutation] = nodal_out
        y[nq:nv] = cho_solve(rotations,x[nq:nv])
        y[nv:-4] = cho_solve(schur,x[nv:-4])
        y[-4:] = x[-4:]/gauge_energy
        return y
    rng = np.random.default_rng(173)
    x,y = rng.normal(size=(2,dim))
    px,py = precon(x),precon(y)
    symmetry = abs(x@py-px@y)/(np.linalg.norm(x)*np.linalg.norm(py))
    if symmetry>pin["thresholds"]["symmetry_probe"] or x@px<=0 or y@py<=0:
        raise ValueError("PRECONDITIONER_SYMMETRY_PROBE")
    count = []
    z,info = minres(H,rhs,M=LinearOperator(H.shape,matvec=precon),rtol=1e-15,
                    maxiter=pin["thresholds"]["iterations"],callback=lambda _:count.append(1),check=True)
    original = T@z
    residue = float(np.linalg.norm(A@original-b)/np.linalg.norm(b))
    coeff = components(original,expected)
    result = dict(seconds=time.monotonic()-start,SPD_factors=True,SPD_symmetry_probe=float(symmetry),
                  MINRES_info=int(info),iterations=len(count),true_residual_original=residue,
                  coefficients_S5=coeff,pressure_and_trace_Schur="joint inverse-diagonal energy Gram",
                  gauge="four positive constraint row energies",rotations="explicit 3x3 dense Cholesky",
                  projected_trace_norm_qualified=False,qualified=False,
                  residual_pass=residue<=pin["thresholds"]["true_residual"],
                  coefficient_pass=coeff["original_velocity"]<=pin["thresholds"]["original_S5_coefficients"])
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")

if __name__ == "__main__":
    run(*(Path(x) for x in sys.argv[1:]))
