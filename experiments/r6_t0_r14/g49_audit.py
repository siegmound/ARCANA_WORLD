"""Offline block audit of sealed R11/R12 operators and R13/R14 G49 states."""
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
from scipy import sparse

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent/"r6_t0_r12"),str(HERE.parent/"r6_t0_r13")]
from gravity import digest, load, sealed
from postflight import read_state, petsc, components

PIN = load(HERE.parent/"r6_t0_r13/contract.json")
PROPOSED = load(HERE/"g49_equivalence_proposed.json")
R13 = "470d3aadad2d7d3282dbdce28978885b243bb6963074d2dff23960ac44f73f8d"


def inputs(r11,r12):
    def parent(root,key,prior):
        return sealed(root,key,PIN[f"R{prior}_manifest"])
    output = {}
    for cells,base in ((62,2),(496,4)):
        folder = f"s5_{cells}"
        layout = load(parent(r11,f"{folder}/layout.json",11))
        native = [parent(r12,f"mpi/state_{base}_{r}.petsc",12) for r in (1,2,4,8)]
        Q = sparse.load_npz(parent(r11,f"{folder}/operator.npz",11))
        f = np.load(parent(r11,f"{folder}/rhs.npy",11))
        A,b = petsc(native[0])
        assert A.shape==Q.shape
        output[cells] = (layout, Q,f,A,b,[digest(path) for path in native])
    return output


def block_errors(layout,Q,f,A,b):
    nv, npres, nl = (layout[name] for name in ("nv","npres","nl"))
    p,t,g = nv+npres,nv+npres+nl,nv+npres+nl+3
    v = slice(0,nv)
    blocks = {"velocity": ((v,v),), "divergence": ((slice(nv,p),v),(v,slice(nv,p))),
              "normal_trace":((slice(p,t),v),(v,slice(p,t))),
              "rotation_gauge":((slice(t,g),v),(v,slice(t,g))),
              "pressure_gauge":((slice(g,None),slice(nv,p)),(slice(nv,p),slice(g,None)))}
    result = {}
    difference = A-Q
    accounted = 0
    thresholds = PROPOSED["operators"]["blocks"]
    for name,indices in blocks.items():
        differences = [difference[i].data for i in indices]
        accounted += sum(len(d) for d in differences)
        delta = math.sqrt(sum(float(d@d) for d in differences))
        baseline = math.sqrt(sum(float(Q[i].data@Q[i].data) for i in indices))
        result[name] = dict(normalized=delta/max(1.,baseline),absolute=delta,
                            max_entry=max(float(np.max(abs(d),initial=0.)) for d in differences),
                            threshold=thresholds[name])
    unexpected = difference.nnz-accounted
    result["RHS"] = dict(normalized=float(np.linalg.norm(b-f)/max(1.,np.linalg.norm(f))),
                         absolute=float(np.linalg.norm(b-f)),max_entry=float(np.max(abs(b-f))),threshold=thresholds["RHS"])
    return result,unexpected


def energy_and_cancellation(M,K,x,ref,nv):
    d = x[:nv]-ref[:nv]
    a = d.copy()
    a[-3:] = 0
    b = d-a
    def quadratic(u):
        return float(u@(M@u))
    def norm(v,J):
        z=float(v@(J@v))
        if z<0.:
            raise ValueError("NEGATIVE_ENERGY")
        return math.sqrt(z)
    physical=norm(d,M)
    return dict(Q2_L2_absolute=norm(a,M),rotation_L2_absolute=norm(b,M),cross_term_twice=float(2.*a@(M@b)),
                recombined_L2=physical,L2_scaled=physical/max(1.,norm(ref[:nv],M)),
                cancellation_ratio=physical / max(np.finfo(float).tiny,math.sqrt(quadratic(a)+quadratic(b))),
                unshifted_viscous_energy_scaled=norm(d,K)/max(1.,norm(ref[:nv],K)))


def run(out,r11,r12,r13,evidence):
    operators = inputs(r11,r12)
    blocks = {}
    for n,(layout,Q,f,A,b,hashes) in operators.items():
        errors,unexpected = block_errors(layout,Q,f,A,b)
        blocks[n] = dict(errors=errors,delta_entries_outside_reported_blocks=unexpected,rank_operator_sha256=hashes,
                         bitwise_same_frozen_serialization=len(set(hashes))==1)
    layout,Q,f,A,b,_ = operators[496]
    nv = layout["nv"]
    M = sparse.load_npz(sealed(r11,"s5_496/velocity_mass.npz",PIN["R11_manifest"]))
    same = np.load(sealed(r12,"G49_G49_refined.npy",PIN["R12_manifest"])).astype(float)
    refined_s5 = np.load(sealed(r12,"S5_S5_refined.npy",PIN["R12_manifest"])).astype(float)
    historical = load(sealed(r13,"resume/postflight/postflight.json",R13))
    archived = {}
    for method in ("exact","pressure","rational"):
        x=read_state(sealed(r13,f"wip/pc_retry/{method}.state",R13),A.shape[0])
        archived[method]=dict(same_operator=components(x,same,nv),metrics=energy_and_cancellation(M,A[:nv,:nv],x,same,nv),
                              cross_implementation_refined_S5=energy_and_cancellation(M,Q[:nv,:nv],x,refined_s5,nv),
                              historical_S5_velocity_error=historical["cases"][method]["coefficients_S5"]["original_velocity"])
    run_stats = load(evidence/"bounded_exact.solve.json")
    probe = load(evidence/"bounded_exact.probe.json")
    x = read_state(evidence/"bounded_exact.solve.state",A.shape[0])
    residual = float(np.linalg.norm(A@x-b)/np.linalg.norm(b))
    assert abs(residual-run_stats["relative_original_residual"])<1e-12
    row_sum = np.asarray(abs((Q[:nv,:nv]+M)[:-3,:-3]).sum(axis=1)).ravel()/(Q[:nv,:nv]+M).diagonal()[:-3]
    spectra = dict((int(level), [float(q) for q in (bound,low,high)]) for level,bound,low,high in re.findall(
        r"^spectrum level (\d+) down row_bound (\S+) lower (\S+) upper (\S+)$",
        (evidence/"bounded_exact.probe.log").read_text(),re.M))
    assert math.isclose(row_sum.max(),spectra[2][0],rel_tol=1e-12)
    for bound,lo,hi in spectra.values():
        assert 0.<lo<hi and hi>=bound
        mapped_zero=(hi+lo)/(hi-lo)
        assert mapped_zero>1. and (4.*mapped_zero**3-3.*mapped_zero)>1.
    mpi = (evidence/"bounded_exact.solve.mpi").read_text()
    msgs = float(re.search(r"^MPI Messages:\s+(\S+)\s+\S+\s+\S+\s+(\S+)",mpi,re.M)[2])
    reductions = float(re.search(r"^MPI Reductions:\s+(\S+)",mpi,re.M)[1])
    result = dict(operators=blocks,full_independent_quadrature_replica=False,proposal_active=False,
                  archived_R13_reference_states=archived, G49_R7=dict(probe=probe,solve=run_stats,independent_original_residual=residual,
                    comparison_same_frozen=components(x,same,nv),spectrum_bounds=spectra,independent_fine_row_bound=float(row_sum.max()),
                    MPI_message_count_PETSc=msgs,MPI_reductions_PETSc=reductions,
                    smoother_residual_formula="r3(lambda)=T3((h+l-2 lambda)/(h-l))/T3((h+l)/(h-l)); |r3|<1 for 0<lambda<=row_bound",
                    multigrid_energy_formula="2B-BAB plus (I-BA) P C P^T (I-AB); coarse Jacobi is positive",
                    proof_scope="SPD Galerkin levels when interpolation has full column rank; empirical action verified on the frozen hierarchy",
                    staged_pressure_and_rational="NOT_RUN_RESIDUAL_GATE", historical_gate="FAIL"))
    with out.open("x") as handle:
        json.dump(result,handle,indent=2,allow_nan=False)
        handle.write("\n")


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
