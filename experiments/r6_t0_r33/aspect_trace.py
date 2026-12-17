"""Minimum-L2 analytical trace on the observed hanging-constrained Q2 boundary."""
from collections import defaultdict
from pathlib import Path
import math
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import splu

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent/"r6_t0_r32"))
from aspect_lift import OUT, PARENT, analytical_velocity, constraint, read, sha, write


def boundary():
    ids = defaultdict(dict)
    owners = {}
    for line in (OUT/"G45_s0_r0_FACES.dat").open():
        cell, face, point, owner, *values = line.split()
        key = cell, int(face)
        owners[key] = int(owner)
        ids[key][int(point)] = [int(x) for x in values[-3:]]
    samples = {}
    for line in (PARENT/"native_geometry_coupon/boundary.txt").open():
        version, cell, face, owner, *values = line.split()
        if version != "1":
            continue
        key = cell, int(face)
        assert owners[key] == int(owner)
        samples[key] = np.asarray(values, dtype=float).reshape((49, 7))
    assert ids.keys() == samples.keys()
    return ids, owners, samples


def shape_q7():
    p = (np.polynomial.legendre.leggauss(7)[0]+1)/2
    basis = np.column_stack((2*(p-.5)*(p-1), 4*p*(1-p), 2*p*(p-.5)))
    return np.kron(basis, basis)


def audit(work):
    face_ids, owners, samples = boundary()
    ids = np.array(sorted({dof for mapping in face_ids.values() for triad in mapping.values() for dof in triad}))
    positions = {x: j for j, x in enumerate(ids)}
    row, col, val = [], [], []
    analytic, weights, normals, sides = [], [], [], []
    local_basis = shape_q7()
    off = 0
    for face, data in sorted(samples.items()):
        indices = np.array([face_ids[face][node] for node in range(9)])
        for k in range(3):
            row.extend((off + 3*np.repeat(np.arange(49), 9) + k).tolist())
            col.extend(np.tile([positions[i] for i in indices[:, k]], 49))
            val.extend(local_basis.ravel())
        off += 3*len(data)
        analytic.append(analytical_velocity(data[:, :3]))
        normals.append(data[:, 3:6])
        weights.append(data[:, 6])
        sides.extend([owners[face]]*len(data))
    interp = sparse.coo_matrix((val, (row, col)), shape=(off, len(ids))).tocsr()
    w = np.concatenate(weights)
    target = np.concatenate(analytic)
    n = np.concatenate(normals)
    side = np.array(sides)
    full_flux = np.stack([np.asarray((w[:, None]*n*(side == i)[:, None]).ravel() @ interp).ravel()
                          for i in (0, 1)])

    def native_vector(name):
        values = np.loadtxt(OUT/f"G46_s0_r0_{name}.dat")
        full = np.zeros(int(max(ids.max(), values[:, 0].max())) + 1)
        full[values[:, 0].astype(int)] = values[:, 1]
        return full[ids]

    # Validate tensor-product and face ordering against the independent native
    # exterior operator rather than selecting whichever ordering minimizes error.
    native_q7 = native_vector("PS7") / -10.
    native_q5 = native_vector("PS5") / -10.
    operator_delta = np.linalg.norm(full_flux.sum(axis=0)-native_q7)
    assert operator_delta <= 1e-12
    h = np.loadtxt(OUT/"G46_s0_r0_H.dat")
    h = h[np.isin(h[:, 0], ids)]
    assert np.isin(h[h[:, 1] >= 0, 1], ids).all()
    extension, free, offset = constraint(h, ids)
    assert not np.any(offset)
    matrix = interp@extension
    weighted = matrix.multiply(np.repeat(np.sqrt(w), 3)[:, None]).tocsc()
    normal = (weighted.T@weighted).tocsc()
    inverse = splu(normal)
    best = inverse.solve(weighted.T @ (np.repeat(np.sqrt(w), 3)*target.ravel()))
    reduced_flux = full_flux@extension
    directions = inverse.solve(reduced_flux.T)
    schur = reduced_flux@directions
    assert np.linalg.eigvalsh(schur).min() > 0.
    # The manufactured analytic velocity is tangential on both exact radii.
    # Test the two physical zero-flux conditions without adding a pressure RHS.
    x = best - directions@np.linalg.solve(schur, reduced_flux@best)
    fitted = extension@x
    state = np.loadtxt(OUT/"G46_s0_r0_STATE.dat")
    state = state[state[:, 0].argsort()]
    old = state[ids, 5]
    assert np.max(abs(old - extension@old[free])) < 1e-12
    candidate = (interp@fitted).reshape(-1, 3)
    historic = (interp@old).reshape(-1, 3)
    def errors(x):
        diff = np.linalg.norm(x-target, axis=1)
        return {"surface_weighted_RMS_m_s": math.sqrt(float(w@diff**2)/float(w.sum())),
                "quadrature_max_point_deviation_m_s": float(diff.max())}
    flux = full_flux@fitted
    geom_q5 = float(native_q5@fitted)
    assert np.max(abs(flux)) < 1e-10 and abs(geom_q5) < 1e-10
    assert errors(candidate)["surface_weighted_RMS_m_s"] <= errors(historic)["surface_weighted_RMS_m_s"]
    np.savez_compressed(work/"aspect_corrected_trace.npz", ids=ids, velocity_m_s=fitted, original_m_s=old)
    return {
        "verdict": "PASS_OFFLINE_ADMISSIBLE_Q2_TRACE", "R31_serial": "FAIL_CORRECTED_ADAPTIVE_GATE",
        "R33_serial": "NOT_EXECUTED", "MPI": "BLOCKED_SERIAL_PREDECESSOR",
        "matrix": "Solve the Q2 Gauss-7 area-weighted least-squares problem on hanging masters, with separate physical zero flux constraints on both shell boundaries.",
        "native_surface_operator_L2_abs": float(operator_delta),
        "gauss7_flux_by_boundary_m3_s": flux.tolist(),
        "native_gauss5_net_flux_m3_s": geom_q5,
        "max_constraint_replay_m_s": float(np.max(abs(fitted-extension@fitted[free]))),
        "previous": errors(historic), "candidate": errors(candidate),
        "maximum_master_change_m_s": float(np.max(abs(fitted[free]-old[free]))),
        "fit_dof_count": len(ids), "master_dof_count": len(free),
        "raw_sha256": sha(work/"aspect_corrected_trace.npz"),
        "signs": "Outward flux, separate inner and outer normals from the R31 conforming Q4 coupon.",
    }


if __name__ == "__main__":
    output = Path(sys.argv[1])
    write(output / "aspect.json", audit(output))
