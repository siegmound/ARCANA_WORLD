"""Compare owner-assembled operators and solutions with independent S5."""
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy.sparse import bmat, csr_matrix, eye
from scipy.sparse.linalg import LinearOperator, minres

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "r6_t0_r9/g49"))
from operator_audit import components, petsc, physical


def conditioned(A, b, state, modes):
    """Invertible Q2/rotation congruence and full-size diagonal block trial."""
    nq = 12678
    nr = 3
    rest = A.shape[0] - nq - nr
    Q = csr_matrix(modes[:nq])
    transform = bmat([[eye(nq), Q, None], [None, eye(nr), None],
                      [None, None, eye(rest)]], format="csr")
    inverse = bmat([[eye(nq), -Q, None], [None, eye(nr), None],
                    [None, None, eye(rest)]], format="csr")
    H = transform.T @ A @ transform
    p = transform.T @ b
    z = inverse @ state
    relative = lambda a, d: float(np.linalg.norm(a-d)/max(1., np.linalg.norm(d)))
    # Diagonal of the velocity energy and Jacobi-inverse Schur Gram.
    # This tests a candidate, without substituting a trace norm for qualification.
    nv = nq + nr
    primal = H.diagonal()[:nv]
    if np.any(primal <= 0):
        raise ValueError("VELOCITY_BLOCK_DIAGONAL")
    B = H[nv:, :nv]
    schur = np.asarray(B.power(2) @ (1/primal)).ravel()
    C = H[nv:, nv:]
    positive = np.r_[primal, schur + np.asarray(C.power(2).sum(axis=1)).ravel()]
    if np.any(positive <= 0):
        raise ValueError("BLOCK_PRECONDITIONER_NOT_SPD")
    precon = LinearOperator(H.shape, matvec=lambda x:x/positive)
    iterations = []
    trial, info = minres(H,p,M=precon,rtol=1e-12,maxiter=400,
                         callback=lambda x:iterations.append(1),check=True)
    return dict(inverse_error=relative(transform@z,state),
                original_to_congruent_residual_error=relative(H@z-p,transform.T@(A@state-b)),
                nonprimal_constraints_error=relative((H@z)[nv:],(A@state)[nv:]),
                original_modes_residual=[float(np.linalg.norm(q)) for q in (A@modes).T],
                congruent_modes_residual=[float(np.linalg.norm(q)) for q in (H@(inverse@modes)).T],
                symmetry_rel=float(np.linalg.norm((H-H.T).data)/np.linalg.norm(H.data)),
                MINRES=dict(positive_diagonal_min=float(positive.min()),info=int(info),
                            iterations=len(iterations),true_relative_residual=float(np.linalg.norm(A@(transform@trial)-b)/np.linalg.norm(b)),
                            original_solution_error=components(transform@trial,state)["original_velocity"],
                            pressure_Schur="Jacobi Gram",trace_Schur="Jacobi Gram",qualified=False))


def run(serial, mpi, oracle, out):
    ranks = (1,2,4,8)
    roots = [serial,mpi,mpi,mpi]
    ops = [petsc(root/f"rank_{r}.txt.petsc") for r,root in zip(ranks,roots,strict=True)]
    A,b = ops[0]
    rows = []
    for rank,root,(a,rhs) in zip(ranks,roots,ops,strict=True):
        same_matrix = all(x.tobytes() == y.tobytes() for x,y in (
            (A.indptr,a.indptr),(A.indices,a.indices),(A.data,a.data)))
        same_rhs = rhs.tobytes() == b.tobytes()
        stats = (root/f"rank_{rank}.log").read_text()
        timing = re.search(r"assembled (\S+) solve (\S+) residual (\S+).*aggregate_PSS_KiB (\S+)",stats)
        traffic = re.search(r"owner exchange_bytes (\d+) rhs_max_kahan (\S+) rhs_max_wide (\S+)",stats)
        rows.append(dict(rank=rank,matrix_bitwise=same_matrix,rhs_bitwise=same_rhs,
                          matrix_frobenius_difference=float(np.linalg.norm((a-A).data)),
                          rhs_max_abs_difference=float(np.max(abs(rhs-b))),
                          assembled_s=float(timing[1]),solve_s=float(timing[2]),relative_residual=float(timing[3]),
                          PSS_KiB=float(timing[4]),exchange_payload_bytes=int(traffic[1]),
                          canonical_vs_kahan_RHS_max=float(traffic[2]),canonical_vs_extended_RHS_max=float(traffic[3])))
    if not all(v["matrix_bitwise"] and v["rhs_bitwise"] for v in rows):
        raise ValueError(f"OWNER_ASSEMBLY_PARITY {rows}")
    ref = np.load(oracle/"4_state.npy")
    states = [np.loadtxt(root/f"rank_{r}.txt")[:,2] for r,root in zip(ranks,roots,strict=True)]
    errors, angles, modes = physical([x-ref for x in states],ref)
    for x,r,e in zip(states,rows,errors,strict=True):
        r["coefficients"] = components(x,ref)
        r["physical_L2_relative"] = e
        r["S5_velocity_pass"] = r["coefficients"]["original_velocity"] <= 1e-10
    result = dict(owner_assembly_pass=True, S5_velocity_all_pass=all(r["S5_velocity_pass"] for r in rows),
                  rows=rows,rotation_distance=angles,basis_and_block_trial=conditioned(A,b,states[0],modes),
                  mesh_bootstrap="retained rank 0 topology; distributed contribution ownership verified",
                  native_cases=0,restart_cases=0)
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")

if __name__ == "__main__":
    run(*(Path(x) for x in sys.argv[1:]))
