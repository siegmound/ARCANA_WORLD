"""Audit the twelve R22 witnesses on the sealed R11 triangle bathymetry."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from numpy.polynomial.legendre import leggauss

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r15"))
from ocean import R11, R12, gsw, load, properties, sea_pressure, sealed

MOLAR = {"N2": .0280134, "O2": .0319988, "Ar": .039948, "CO2": .0440098}


def ocean(profile, level, floor, solid_angle, R, GM, sa, surface_pressure):
    depth = level - floor
    radius = R + level
    max_depth = depth.max()

    def temperature(d):
        return profile["deep_K"] + (profile["surface_K"] - profile["deep_K"]) * np.exp(-d / profile["scale_m"])

    def derivative(d, state):
        pressure = state[0]
        rho, h = properties(sa, temperature(d), pressure)
        r = radius - d
        return [rho * GM / r**2, rho * r**2, rho * h * r**2]

    solution = solve_ivp(derivative, (0, max_depth), [surface_pressure, 0., 0.],
                         method="DOP853", rtol=1e-11, atol=1e-7, max_step=max_depth / 32, dense_output=True)
    if not solution.success:
        raise ValueError(solution.message)
    pressure, mass, enthalpy = solution.sol(depth)
    nodes, weights = leggauss(64)
    probe = np.r_[0., (nodes + 1.) * max_depth / 2., max_depth]
    sea_dbar = sea_pressure(solution.sol(probe)[0])
    t = temperature(probe)
    rho, h = properties(sa, t, solution.sol(probe)[0])
    if not (0 <= sa <= 42 and sea_dbar.min() >= -.2 and sea_dbar.max() <= 10000 and np.isfinite(rho + h).all()):
        raise ValueError("GSW property envelope exceeded")
    measure = weights * (radius - probe[1:-1])**2 * max_depth / 2.
    check = np.array([measure @ rho[1:-1], measure @ (rho * h)[1:-1]])
    quad_error = np.max(abs(check / solution.sol(max_depth)[1:] - 1.))
    if quad_error > 1e-10:
        raise ValueError("Ocean quadrature cross-check failed")
    wet_mass = solid_angle @ mass
    volume = solid_angle @ (depth * (radius**2 + radius * (radius - depth) + (radius - depth)**2) / 3.)
    return {
        "sea_level_m": level, "wet_area_reference_m2": solid_angle.sum() * R**2,
        "max_depth_m": max_depth, "volume_m3": volume, "bottom_pressure_max_Pa": pressure.max(),
        "density_range_kg_m3": [rho.min(), rho.max()],
        "water_kg": wet_mass * (1 - sa / 1000), "solutes_kg": wet_mass * sa / 1000,
        "liquid_enthalpy_J_TEOS10_reference": solid_angle @ enthalpy,
        "profile_freezing_margin_K_sampled": float(np.min(t - 273.15 - gsw.t_freezing(sa, sea_dbar, 0.))),
        "deepest_column_quadrature_relative": quad_error,
    }


def audit(roots):
    if gsw.__version__ != "3.6.23":
        raise ValueError("Unexpected GSW version")
    r11, r12, r20, r22 = roots
    source = load(r20 / "T0_inputs.json")
    design = load(r22 / "t0_review.json")
    gravity = load(sealed(r12, "gravity_certificate.json", R12))
    stocks = load(sealed(r12, "ensemble_retry/ensemble.json", R12))
    cohorts = {f'{r["family"]}_{r["variant"]}': r["result"]["allocation_kg_per_kg"] for r in stocks["rows"]}
    assert gravity["verdict"] == "PASS"
    R, GM, total = (gravity[key] for key in ("R_reference_m", "GM_m3_s2", "derived_mass_total_kg"))
    lo, hi = load(sealed(r11, "geography/geography.json", R11))["shoreline_interval_m"]
    with np.load(sealed(r11, "geography/triangle_ledger.npz", R11)) as data:
        wet = data["ocean_elevation_known"].astype(bool)
        land = data["land"].astype(bool)
        if not np.all(wet ^ land):
            raise ValueError("Unknown or overlapping land/wet geometry")
        rock = data["rock_top_elevation_m"]
        floor, lookup = np.unique(rock[wet], return_inverse=True)
        weights = np.bincount(lookup, weights=data["solid_angle_sr"][wet])
        if floor.max() > lo or rock[land].min() < hi:
            raise ValueError("R11 shoreline mask changed")
    by_id = {row["id"]: row for row in source["candidates"]}
    records = []
    for scenario in design["alternatives"]:
        for row in scenario["element_stock_witnesses"]:
            ident = row["dossier"]
            parent = by_id[ident]
            gases = {k: row["gas_mass_kg"][f"{k}_kg"] for k in MOLAR}
            count = {k: gases[k] / MOLAR[k] for k in MOLAR}
            ppm = 1e6 * count["CO2"] / sum(count.values())
            dry = sum(gases.values())
            oxygen_in_co2 = count["CO2"] * .0319988
            carbon_in_co2 = count["CO2"] * .012011
            element = {key: value * total for key, value in cohorts[ident]["atmosphere"].items() if value}
            prior_carbon = cohorts[ident]["mantle"]["C"] * total
            water = row["liquid_kg"] + row["vapor_kg"] + row["ice_kg"]
            errors = {"N": gases["N2"] / element["N"] - 1, "O": (gases["O2"] + oxygen_in_co2) / element["O"] - 1,
                      "Ar": gases["Ar"] / element["Ar"] - 1, "dry_gas": dry / (sum(element.values()) + carbon_in_co2) - 1,
                      "mantle_C_debit": carbon_in_co2 / row["carbon_for_CO2_from_mantle_kg"] - 1,
                      "mantle_C_remaining": (prior_carbon - carbon_in_co2) / row["mantle_carbon_review_balance_kg"] - 1,
                      "water_partition": water / parent["liquid_water_kg"] - 1, "CO2": ppm / (1e6 * row["CO2_mol_per_mol"]) - 1}
            if set(element) != {"N", "O", "Ar"} or max(map(abs, errors.values())) > 1e-12 or prior_carbon <= carbon_in_co2:
                raise ValueError(f"T0 stock witness mismatch: {ident}")
            pressure = (dry + row["vapor_kg"]) * GM / (4 * np.pi * R**4)
            molar = dry / sum(count.values())
            # Bolton liquid-water saturation reference at the proposed surface T.
            celsius = scenario["atm"]["surface_ref_K"] - 273.15
            es = 611.2 * np.exp(17.67 * celsius / (celsius + 243.5))
            vapor_pressure = es * scenario["atm"]["initial_RH_ref"]
            epsilon = .01801528 / molar
            q_surface = epsilon * vapor_pressure / (pressure - (1 - epsilon) * vapor_pressure)
            sa = 1000 * parent["solutes_kg"] / (parent["solutes_kg"] + row["liquid_kg"])
            datum = parent["analytic_ocean"]["sea_level_m"]
            if not lo < datum < hi:
                raise ValueError("Isothermal parent datum outside SOURCE shoreline bracket")
            column = ocean(scenario["ocean"], datum, floor, weights, R, GM, sa, pressure)
            column["water_relative_to_target"] = column["water_kg"] / row["liquid_kg"] - 1
            column["solutes_relative_to_target"] = column["solutes_kg"] / parent["solutes_kg"] - 1
            records.append({
                "scenario": scenario["id"], "dossier": ident, "accounting_relative_errors": errors,
                "dry_mass_kg": dry, "CO2_ppm": ppm, "dry_molar_mass_kg_mol": molar, "gas_mass_kg": gases,
                "hypothetical_mantle_carbon_debit_kg": carbon_in_co2, "oxygen_reassigned_kg": oxygen_in_co2,
                "vapor_kg": row["vapor_kg"], "liquid_kg": row["liquid_kg"], "ice_kg": row["ice_kg"],
                "area_pressure_proxy_Pa": pressure, "surface_q_from_proposed_RH": q_surface,
                "column_q_target": row["vapor_kg"] / (dry + row["vapor_kg"]),
                "SA_reference_g_kg": sa, "ocean_probe": column,
            })
    if len(records) != 12:
        raise ValueError("Incomplete review cohort")
    return {"selected": None, "physical_authorized": False, "R14": "RATIFIED_CANDIDATE_REFERENCE",
            "shoreline_open_interval_m": [lo, hi], "GSW": gsw.__version__, "witnesses": records,
            "ocean_scope": "Conditional spherical reference-composition liquid at fixed R20 parent datum and approximate atmospheric pressure. Integrated thermal-profile perturbation, no stock adjustment or datum inversion. No terrestrial salinity anomaly atlas.",
            "atmosphere_scope": "Stock accounting and surface saturation check. Column humidity, trace species, real transfer pathway and hydrostatic moist profiles unbound."}


if __name__ == "__main__":
    base = Path(sys.argv[1])
    roots = [next((base / f"ARCANA_R6_T0_R{n}_DELIVERY_NEW01/extracted").iterdir()) for n in (11, 12, 20, 22)]
    report = audit(roots)
    with Path(sys.argv[2]).open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
