"""Reconcile native NEMO snapshots with the independently frozen Contract A."""
import json
from pathlib import Path
import re
import struct
import sys

import numpy as np

from nemo_column import ARMS, digest

JOBS = dict(zero="nemo_zero_recovery", water="nemo_water", solution="nemo_solution")


def decode(path):
    stream = memoryview(path.read_bytes())
    header = struct.Struct("<9i")
    while stream:
        step, before, now, after, phase, ni, nj, nk, width = header.unpack_from(stream)
        if (ni, nj, nk, width) != (5, 5, 4, 8) or {before, now, after} != {1, 2, 3}:
            raise ValueError("Unexpected native dimensions, precision or time slots")
        stream = stream[header.size:]

        def read(shape):
            nonlocal stream
            size = int(np.prod(shape))
            values = np.frombuffer(stream[:size * width], dtype="<f8").reshape(shape, order="F")
            stream = stream[size * width:]
            if not np.all(np.isfinite(values)):
                raise ValueError("Nonfinite native snapshot")
            return values

        xy, xyz = (ni, nj), (ni, nj, nk)
        rho, area, tmask, umask, vmask = (read(s) for s in ((1,), xy, xyz, xyz, xyz))
        emp, emp_b, sfx = (read(xy) for _ in range(3))
        ssh = [read(xy) for _ in range(3)]
        layers, salinity = ([read(xyz) for _ in range(3)] for _ in range(2))
        u, v = read(xyz), read(xyz)
        i, j = 2, 2
        wet = np.zeros(xyz)
        wet[i, j, :3] = 1
        if not (np.array_equal(tmask, wet) and area[i, j] == 25 and
                np.all(umask == 0) and np.all(vmask == 0) and
                np.all(u == 0) and np.all(v == 0)):
            raise ValueError("Geometry or closed-face transport mismatch")
        if any(np.count_nonzero(a) != int(a[i, j] != 0) for a in (emp, emp_b, sfx)):
            raise ValueError("Unbound forcing outside owner")
        dz = np.array([a[i, j, :3] for a in layers])
        salt = np.array([a[i, j, :3] for a in salinity])
        volumes = dz.sum(axis=1) * area[i, j]
        tracers = (dz * salt).sum(axis=1) * area[i, j]
        yield {"step": step, "phase": phase, "slots_BNA": [before, now, after],
               "density": float(rho[0]), "surface_flux_BN_and_salt": [emp_b[i,j], emp[i,j], sfx[i,j]],
               "SSH_BNA_m": [a[i, j] for a in ssh], "layer_BNA_m": dz.tolist(),
               "salinity_BNA_g_per_kg": salt.tolist(), "volume_BNA_m3": volumes.tolist(),
               "tracer_BNA_g_kg_m3": tracers.tolist()}


def audit_arm(path, gate, arm):
    records = list(decode(path / "native.bin"))
    if [(r["step"], r["phase"]) for r in records] != [(t, p) for t in (1, 2) for p in (0, 1, 2)]:
        raise ValueError("Incomplete native Euler/filter observations")
    if any(r["density"] != gate["reference_density_kg_m3"] for r in records):
        raise ValueError("Reference density mismatch")
    init, candidate, commit, later_init, later_candidate, later_commit = records
    if init["layer_BNA_m"][1] != [5.] * 3 or init["salinity_BNA_g_per_kg"][1] != [34.] * 3:
        raise ValueError("Initial owned-column state mismatch")
    flux, fraction = ARMS[arm]
    expected = gate["expected"][arm]
    maxima = {}
    residuals = {}
    rn_atfp = float(re.search(r"(?mi)^\s*rn_atfp\s*=\s*([0-9.eE+-]+)", (path / "namelist_ref").read_text())[1])
    rho = gate["reference_density_kg_m3"]
    expected_fluxes = [[-flux, -flux, 1000 * flux * fraction], [-flux, 0, 0]]
    forcing_errors = max(abs(a - b) for r in records for a,b in
        zip(r["surface_flux_BN_and_salt"], expected_fluxes[r["step"] - 1], strict=True))
    for label, key, storage, stored in (
        ("volume_m3", "volume_BNA_m3", 375., expected["volume_m3"]),
        ("tracer_g_kg_m3", "tracer_BNA_g_kg_m3", 12750., expected["tracer_g_kg_m3"]),
    ):
        before, now, after = later_candidate[key]
        source_increment = stored
        expected_filtered = now + rn_atfp * (after - 2*now + before + source_increment)
        residuals[label] = {
            "Euler_candidate_minus_expected": candidate[key][2] - storage - stored,
            "Euler_commit_minus_expected": commit[key][1] - storage - stored,
            "leapfrog_candidate_minus_applied_previous_weight": after - later_init[key][0] - stored,
            "leapfrog_commit_minus_expected": later_commit[key][1] - storage - stored,
            "leapfrog_filter_before_replay": later_commit[key][0] - expected_filtered,
        }
        maxima[label] = max(map(abs, residuals[label].values()))
    geometry_residual = max(abs(v - 375. - 25. * z) for r in records if r["phase"] != 0
                            for v, z in zip(r["volume_BNA_m3"][:2 if r["phase"] == 2 else 3],
                                            r["SSH_BNA_m"][:2 if r["phase"] == 2 else 3], strict=True))
    return {"raw_sha256": digest(path / "native.bin"), "records": records, "expected": expected,
            "filter_coefficient": rn_atfp, "rho0_kg_m3": rho, "residuals": residuals,
            "max_absolute_residuals": maxima, "geometry_residual_m3": geometry_residual,
            "forcing_max_absolute_residual": forcing_errors,
            "pass": bool(all(error <= gate["gates"][label] for label, error in maxima.items())
                    and geometry_residual <= gate["gates"]["volume_m3"] and forcing_errors <= 2e-15)}


def audit(work):
    gate = json.loads((work / "nemo_prelaunch_recovery.json").read_text())
    arms = {name: audit_arm(work / job, gate, name) for name, job in JOBS.items()}
    return {"verdict": "PASS_R27_CONTRACT_A_VOLUME_TRACER_ONLY" if all(a["pass"] for a in arms.values())
            else "FAIL_R27_CONTRACT_A", "prelaunch": gate, "arms": arms,
            "native_stencils": {"Euler_SSH": "60 s × mean(emp_b,emp); native initial emp_b copies emp",
                                "leapfrog_SSH": "120 s × mean(emp_b,emp)",
                                "Euler_tracer": "60 s × sfx/rho0 at first wet cell",
                                "leapfrog_tracer": "120 s × sfx/rho0 at first wet cell",
                                "filter": "Native modified Asselin with 60 s previous/current boundary correction"},
            "ABI": json.loads((work / "nemo_smoke/identity.json").read_text()),
            "build": json.loads((work / "nemo_build/identity.json").read_text()),
            "contract_B": "BLOCKED_INDEPENDENT_PHYSICAL_COMPONENT_MASSES",
            "P3": "BLOCKED_PHYSICAL_ENDPOINT_INVENTORIES"}


if __name__ == "__main__":
    root, target = map(Path, sys.argv[1:])
    report = audit(root)
    with target.open("x") as f:
        json.dump(report, f, indent=2, allow_nan=False)
        f.write("\n")
