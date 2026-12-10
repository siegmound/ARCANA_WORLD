"""Check the initial native SP inventory from the pinned dtatsd depth map."""
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r22"))
from nemo_ledger import data, integrate


def audit(root):
    base = "nemo_run_NEW03/"
    mesh = data(root, base + "mesh_mask.nc")
    wet = mesh["tmask"].ravel().astype(bool)
    thickness = mesh["e3t_0"].ravel()[wet]
    depths = mesh["gdept_0"].ravel()[wet]
    interpolation_depths = mesh["gdept_1d"].ravel()
    initial_file = data(root, base + "init_PAPASTATION_m06d15.nc")
    field = initial_file["vosaline"][0]
    source = field[:, 1, 1]
    if not np.all(field == source[:, None, None]):
        raise ValueError("Non-identical PAPA input halo values")
    if len(source) != len(interpolation_depths) or wet.sum() != 66 or not np.all(np.diff(interpolation_depths) > 0):
        raise ValueError("Unexpected vertical support")
    if depths.max() > interpolation_depths[-1]:
        raise ValueError("Case outside the audited dtatsd interpolation branch")
    initial = np.interp(depths, interpolation_depths, source)
    flux = data(root, "papa_1ts_native_terms.nc")
    restart = data(root, base + "C1D_PAPA_00000240_restart.nc")
    dt = float(restart["rdt"])
    clock = flux["time_instant"]
    if len(clock) != 240 or dt != 360 or np.any(np.diff(clock) != dt) or np.any(flux["surface_salt_flux"]):
        raise ValueError("Unexpected clock or real salt flux")
    xios_initial = flux["SP_native"][0].ravel()[wet]
    xios_flux = flux["water_x_SP"].ravel()
    force = xios_flux.astype(float) / 1026.
    reconstructed = integrate(force, dt, .1)
    raw = [(restart[name].ravel()[wet] - source[wet]) @ thickness for name in ("sb", "sn")]
    mapped = [(restart[name].ravel()[wet] - initial) @ thickness for name in ("sb", "sn")]
    residual = [float(actual - expected) for actual, expected in zip(mapped, reconstructed, strict=True)]
    # For 0 <= alpha <= 0.5 both recurrence rows are convex combinations
    # of the preceding time levels plus nonnegative weights on the two fluxes.
    # This propagates a half-ULP absolute bound for each float32 XIOS sample.
    force_bound = np.spacing(abs(xios_flux)).astype(float) / (2 * 1026.)
    bounds = integrate(force_bound, dt, .1)
    threshold = json.loads((HERE / "contract.json").read_text())["nemo"]["threshold_SP_m"]
    return {
        "scope": "Offline reconstructed native practical-salinity column integral, fixed wet support",
        "wet_levels": int(wet.sum()), "wet_thickness_m": float(thickness.sum()), "owned_area_m2": float(mesh["e1t"].item() * mesh["e2t"].item()),
        "first_xios_SP_matches_mapped_float32": bool(np.array_equal(initial.astype(np.float32), xios_initial)),
        "first_xios_SP_also_matches_unmapped_float32": bool(np.array_equal(source[wet].astype(np.float32), xios_initial)),
        "initial_input_dtype": str(field.dtype), "xios_dtype": str(xios_flux.dtype), "restart_dtype": str(restart["sn"].dtype),
        "raw_initial_SP_m": float(source[wet] @ thickness), "mapped_initial_SP_m": float(initial @ thickness),
        "independent_initial_offset_SP_m": float((initial - source[wet]) @ thickness),
        "bottom_wet_depth_m": float(depths[-1]), "bottom_nominal_depth_m": float(interpolation_depths[wet][-1]),
        "bottom_initial_SP_raw_mapped": [float(source[wet][-1]), float(initial[-1])],
        "original_residual_SP_m": [float(actual - expected) for actual, expected in zip(raw, reconstructed, strict=True)],
        "mapped_residual_SP_m": residual,
        "xios_flux_roundoff_bound_SP_m": bounds,
        "last_flux_restart_minus_xios_SP_m_s": float(restart["sbc_sc_b"].item() - force[-1]),
        "last_flux_roundoff_bound_SP_m_s": float(force_bound[-1]),
        "threshold_SP_m": threshold,
        "budget_verdict": "PASS_RECONSTRUCTED_SP_ONLY" if max(abs(x) + b for x, b in zip(residual, bounds, strict=True)) <= threshold else "FAIL",
        "native_initial_double_precision_dump_available": False,
        "historical_R21": "FAIL", "historical_R22": "FAIL", "physical_salt_mass": "UNQUALIFIED",
    }


if __name__ == "__main__":
    report = audit(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
