"""Attribute the R31 residual using the retained affine rows and exterior flux."""
import math
from pathlib import Path
import sys

import numpy as np
from scipy import sparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r31"))
from identity import REPO, read, sha, write
sys.path.insert(0, str(HERE.parent / "r6_thermo_provider_pilot_v1/g46_constrained_gauge_v1"))
from oracle import constraint

PARENT = REPO.parent / "ARCANA_R6_T0_R31_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R31_20261212_NEW01"
OUT = PARENT / "native_amr_bound_1/output"


def analytical_velocity(x):
    """Cartesian form of the pinned HollowSphere prescription at m=3."""
    r = np.linalg.norm(x, axis=1)
    n = x / r[:, None]
    nz = n[:, 2]
    a = 4 * (0.5**-3 - 1) / (0.5**-7 - 1)
    b = -3 * (0.5**4 - 1) / (0.5**7 - 1)
    f = a / r**6 + b*r
    g = -2/r**2 * (-a/4*r**-4 + b/3*r**3 + 1)
    return g[:, None]*nz[:, None]*n + f[:, None]*np.stack(
        (nz*n[:, 0]-n[:, 1], nz*n[:, 1]+n[:, 0], nz*nz-1), axis=1)


def exterior(vel):
    owners = {}
    nodal = set()
    for line in (OUT / "G45_s0_r0_FACES.dat").open():
        cell, face, _, owner, *values = line.split()
        owners[cell, int(face)] = int(owner)
        nodal.add(tuple(map(int, values[-3:])))
    q7 = {}
    for line in (PARENT / "native_geometry_coupon/boundary.txt").open():
        variant, cell, face, owner, *payload = line.split()
        if variant != "1":
            continue
        key = cell, int(face)
        assert owners[key] == int(owner)
        q7[key] = np.asarray(payload, dtype=float).reshape(49, 7)
    assert q7.keys() == owners.keys()

    by_radius = []
    for owner in (0, 1):
        nodes = np.concatenate([data for key, data in q7.items() if owners[key] == owner])
        exact = analytical_velocity(nodes[:, :3])
        by_radius.append(float(nodes[:, 6] @ np.einsum("ij,ij->i", nodes[:, 3:6], exact)))
    idx = np.array(sorted(nodal), dtype=int)
    native = np.array([vel[d, 5] for d in idx.ravel()]).reshape(idx.shape)
    xyz = vel[idx[:, 0], 2:5]
    assert np.array_equal(vel[idx[:, 1], 2:5], xyz) and np.array_equal(vel[idx[:, 2], 2:5], xyz)
    native_hanging = set(np.loadtxt(OUT / "G46_s0_r0_H.dat")[:, 0].astype(int))
    on_hanging = np.array([any(dof in native_hanging for dof in triplet) for triplet in idx])
    discrepancies = np.linalg.norm(native-analytical_velocity(xyz), axis=1)
    assert on_hanging.any() and (~on_hanging).any()
    assert discrepancies[~on_hanging].max() < 1e-12
    return owners, {
        "Q7_analytical_trace_mapped_surface_flux_by_boundary_m3_s": by_radius,
        "Q7_analytical_trace_net_m3_s": math.fsum(by_radius),
        "sampled_GLL_node_count": len(idx),
        "hanging_boundary_nodes": int(on_hanging.sum()),
        "independent_boundary_nodes": int((~on_hanging).sum()),
        "hanging_node_L2_max_vs_analytical_m_s": float(discrepancies[on_hanging].max()),
        "independent_node_L2_max_vs_analytical_m_s": float(discrepancies[~on_hanging].max()),
    }


def audit():
    inherited = read(PARENT / "adaptive.json")
    assert inherited["verdict"] == "FAIL_CORRECTED_ADAPTIVE_GATE"
    state = np.loadtxt(OUT / "G46_s0_r0_STATE.dat")
    state = state[state[:, 0].argsort()]
    ids = state[state[:, 1] < 4, 0].astype(int)
    pressure = state[ids, 1] == 3
    c = np.loadtxt(OUT / "R29_C_r0.dat")
    t, free, lift = constraint(c[c[:, 3] < 4, :3], ids)
    mode = pressure[free].astype(float)
    assert np.max(abs(t@mode-pressure)) < 1e-12
    owners, trace = exterior(state)
    assert np.allclose(lift[~pressure] + (t@state[ids[free], 5])[~pressure],
                       state[ids[~pressure], 5], atol=1e-12, rtol=1e-12)
    full_lift = np.zeros(len(state))
    full_lift[ids] = lift
    rows = {}
    for q, prefix in ((5, "G46"), (7, "R27_Q7")):
        path = OUT / f"{prefix}_s0_r0_"
        def series(name):
            return np.loadtxt(f"{path}{name}.dat", ndmin=2)
        b = series("B")
        act = series("ACTION")
        summary = series("SUMMARY")
        assert int(summary[0, 3]) == q**3
        scale = summary[0, 4]
        coupling = sparse.coo_matrix((b[:, 2], (b[:, 0].astype(int), b[:, 1].astype(int))),
                                     shape=(len(state), len(state))).tocsr()
        pressure_rhs = math.fsum(act[state[act[:, 0].astype(int), 1] == 3, 1])
        pressure_lift = math.fsum((coupling@full_lift)[ids[pressure]])*scale
        surface = series(f"PS{q}")
        volume = series(f"PV{q}")
        flux = -float(surface[:, 1] @ state[surface[:, 0].astype(int), 5])/10
        lift_flux = -float(surface[:, 1] @ full_lift[surface[:, 0].astype(int)])/10
        volume_flux = -float(volume[:, 1] @ full_lift[volume[:, 0].astype(int)])/10
        direct = [[], []]
        for line in open(f"{path}BOUNDARY.dat"):
            cell, face, _, weight, normal_u, *_ = line.split()
            direct[owners[cell, int(face)]].append(float(weight)*float(normal_u))
        by_boundary = [math.fsum(term) for term in direct]
        assert abs(flux-math.fsum(by_boundary)) < 2e-12
        assert abs(lift_flux-flux) < 2e-12
        assert abs(-pressure_lift/scale-volume_flux) < 2e-12
        rows[str(q)] = {
            "bare_RHS_sum": pressure_rhs, "B_times_lift_pressure_scaled": pressure_lift,
            "bare_minus_lift_scaled": pressure_rhs-pressure_lift, "pressure_scale": scale,
            "direct_Gauss5_surface_flux_by_boundary_m3_s": by_boundary,
            "Q2_discrete_net_flux_m3_s": flux, "exterior_lift_net_flux_m3_s": lift_flux,
            "volume_lift_divergence_m3_s": volume_flux,
            "surface_vs_volume_abs_m3_s": abs(lift_flux-volume_flux),
            "historical_normalized_RHS": inherited["corrected_report"]["Q5_Q7"][str(q)]["RHS_compatibility"],
            "historical_aggregate": inherited["corrected_report"]["Q5_Q7"][str(q)]["residual"]["final"]["aggregate"],
        }
    return {
        "status": "FAIL_PRESCRIBED_DISCRETE_NET_NORMAL_FLUX",
        "R31_report_sha256": sha(PARENT / "adaptive.json"),
        "R31_geometry_pass": read(PARENT / "geometry.json")["verdict"],
        "standalone_boundary_comparison": trace, "quadratures": rows,
        "candidate_remediation": "Resolve the hanging-constrained boundary trace in one separately admissible intervention. Design a flux-compatible representation of the analytic data on boundary masters with independent approximation and negative controls. Establish that it obeys the declared boundary accuracy before touching the native solve.",
        "status_of_intervention": "NO_NATIVE_AUTHORITY_OR_ADMISSIBLE_REMEDIATION_YET",
        "ASPECT_MPI": "BLOCKED_SERIAL_PREDECESSOR", "native_invocations": 0,
    }


if __name__ == "__main__":
    write(Path(sys.argv[1]), audit())
