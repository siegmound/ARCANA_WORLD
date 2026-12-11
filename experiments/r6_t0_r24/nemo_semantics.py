"""Compare reference-composition and Boussinesq inventories on retained support."""
import json
from pathlib import Path
import sys

import gsw
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r22"))
from nemo_ledger import data, sealed, MANIFEST


def audit(root, scoped):
    if gsw.__version__ != "3.6.23":
        raise ValueError("GSW runtime drift")
    run = "nemo_run_NEW03/"
    log = sealed(root, run + "ocean.output", MANIFEST).read_text()
    if not all(token in log for token in ("ln_EOS80  =  T", "ln_linssh   =  T", "1026.0000000000000")):
        raise ValueError("Unexpected NEMO formulation")
    mesh = data(root, run + "mesh_mask.nc")
    wet = mesh["tmask"].ravel().astype(bool)
    dz = mesh["e3t_0"].ravel()[wet]
    depth = mesh["gdept_0"].ravel()[wet]
    nominal = mesh["gdept_1d"].ravel()
    area = float(mesh["e1t"].item() * mesh["e2t"].item())
    rho0 = 1026.
    pressure = rho0 * 9.81 * depth / 1e4  # Explicit dbar reference proxy for this semantic sensitivity.
    initial = data(root, run + "init_PAPASTATION_m06d15.nc")
    restart = data(root, run + "C1D_PAPA_00000240_restart.nc")
    conditions = {"mapped_initial": [np.interp(depth, nominal, initial[name][0, :, 1, 1])
                                    for name in ("vosaline", "votemper")]}
    conditions.update({phase: [restart[name].ravel()[wet] for name in names]
                       for phase, names in (("before", ("sb", "tb")), ("now", ("sn", "tn")))})
    records = {}
    for phase, (sp, pt) in conditions.items():
        sr = gsw.SR_from_SP(sp)
        density = gsw.rho(sr, gsw.CT_from_pt(sr, pt), pressure)
        volume = area * dz
        pseudo_mass = rho0 * volume
        surrogate_mass = density * volume
        records[phase] = {
            "SP_m": float(sp @ dz),
            "reference_solute_equivalent_kg": float((sr / 1000) @ pseudo_mass),
            "reference_composition_surrogate_solution_kg": float(surrogate_mass.sum()),
            "reference_composition_surrogate_solute_kg": float((sr / 1000) @ surrogate_mass),
            "reference_composition_surrogate_water_kg": float((1 - sr / 1000) @ surrogate_mass),
        }
    scoped = json.loads(scoped.read_text())
    assert scoped["budget_verdict"] == "PASS_RECONSTRUCTED_SP_ONLY"
    return {
        "native_EOS": "EOS80, potential temperature and Practical Salinity",
        "linear_free_surface": True, "reference_density_kg_m3": rho0, "wet_area_m2": area,
        "virtual_flux": "emp * SP / rho0 with native half-level recurrence; signed salinity tendency at fixed volume",
        "GSW": gsw.__version__, "reference_composition_only": True, "terrestrial_atlas_used": False,
        "pressure_proxy_dbar": "rho0 * 9.81 * gdept_0 / 10000",
        "inventories": records,
        "R23_SP_verdict_retained": scoped["budget_verdict"], "historical_R21": "FAIL", "historical_R22": "FAIL",
        "missing_initial_native_binary64": True, "global_trends_key_linssh": "BLOCKED_UNALLOCATED_R3T",
        "physical_salt_mass": "UNQUALIFIED", "native_runs": 0,
    }


if __name__ == "__main__":
    root, scoped, target = map(Path, sys.argv[1:])
    report = audit(root, scoped)
    with target.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
