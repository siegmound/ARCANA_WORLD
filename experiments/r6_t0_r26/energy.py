"""R26 equilibrium stock roots and separate conditional energy inventories."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.integrate import quad_vec, solve_ivp
from scipy.optimize import brentq

from gsw_scope import CFG, CONTRACT, gsw, low_pressure_property, sea_pressure

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r25"))
from feasibility import R11, R12, column, member, read, sealed
from t0_check import MOLAR
from t0_closure import GAS_CONSTANT, WATER_MOLAR

NAMES = ("solution_mass_kg", "enthalpy_J", "pressure_volume_integral_J",
         "internal_energy_J", "gravitational_energy_J")


def phi(z, radius, gm):
    return gm * z / (radius * (radius + z))


def ocean(profile, level, floor, weights, radius, gm, sa, surface_pressure):
    depths = level - floor
    bottom = depths.max()

    def density_and_terms(depth, p):
        z = level - depth
        r = radius + z
        t = profile["deep_K"] + (profile["surface_K"] - profile["deep_K"]) * np.exp(-depth / profile["scale_m"])
        density, enthalpy = low_pressure_property(sa, t, p)
        mass = density * r**2
        heat = mass * enthalpy
        pv = p * r**2
        potential = mass * phi(z, radius, gm)
        return density, t, np.asarray([mass, heat, pv, heat - pv, potential])

    def derivative(depth, y):
        density, _, terms = density_and_terms(depth, y[0])
        return np.r_[density * gm / (radius + level - depth)**2, terms]

    solution = solve_ivp(derivative, (0, bottom), np.r_[surface_pressure, np.zeros(len(NAMES))],
                         method="DOP853", rtol=1e-11, atol=1e-7, max_step=bottom / 32, dense_output=True)
    if not solution.success:
        raise ValueError(solution.message)
    pressure, *integrated = solution.sol(depths)
    if not (0 <= sa <= 42 and sea_pressure(pressure.max()) <= 10000 and pressure.min() >= surface_pressure):
        raise ValueError("Ocean property envelope")
    nodes, gauss_weights = leggauss(64)
    depth = (nodes + 1.) * bottom / 2.
    p = solution.sol(depth)[0]
    rho, t, terms = density_and_terms(depth, p)
    pressure_increment = (rho * gm / (radius + level - depth)**2) @ gauss_weights * bottom / 2.
    expected = np.r_[solution.y[0, -1] - surface_pressure, solution.y[1:, -1]]
    observed = np.r_[pressure_increment, terms @ gauss_weights * bottom / 2.]
    err = np.max(np.abs((observed - expected) / expected))
    if err > CFG["hydrostatic_and_quadrature_relative_tolerance"]:
        raise ValueError(f"Ocean quadrature error {err}")
    tp = np.r_[t, profile["surface_K"], density_and_terms(bottom, solution.y[0, -1])[1]]
    pp = np.r_[p, surface_pressure, solution.y[0, -1]]
    freezing = np.min(tp - 273.15 - gsw.t_freezing(sa, sea_pressure(pp), 0.))
    if freezing <= 0:
        raise ValueError("Ocean liquid phase unenforced")
    totals = dict(zip(NAMES, np.array(integrated) @ weights, strict=True))
    mass = totals["solution_mass_kg"]
    if abs(totals["enthalpy_J"] - totals["pressure_volume_integral_J"] -
           totals["internal_energy_J"]) / abs(totals["internal_energy_J"]) > 1e-12:
        raise ValueError("Ocean H minus PV mismatch")
    return totals | {"datum_m": level, "SA_reference_g_kg": sa,
                     "p_bottom_max_Pa": pressure.max(), "freezing_margin_min_K": freezing,
                     "quadrature_max_relative_error": err,
                     "water_kg": mass * (1 - sa / 1000), "solutes_kg": mass * sa / 1000}


def atmosphere(candidate, design, radius, gm):
    dry = candidate["dry_species_kg"]
    dry_mass = sum(dry.values())
    dry_molar_mass = dry_mass / sum(dry[name] / MOLAR[name] for name in dry)
    mass = dry_mass + candidate["vapor_kg"]
    gravity = gm / radius**2
    area = 4 * np.pi * radius**2
    witness = {"dry_mass_kg": dry_mass, "dry_molar_mass_kg_mol": dry_molar_mass}
    vapor, pressure, profile, state = column(witness, design["atm"], candidate["lapse_K_km"],
                                             candidate["vapor_kg"], gravity, area,
                                             candidate["isothermal_base_depth_m"])
    if abs(vapor / candidate["vapor_kg"] - 1) > 1e-8 or abs(pressure / candidate["moist_pressure_Pa"] - 1) > 1e-12:
        raise ValueError("R25 atmosphere support changed")
    # Explicit ideal-gas rigid-rotor caloric sensitivity. Zero sensible
    # energy at 273.15 K is a component convention, not a phase join.
    cv_dry = sum(dry[name] * GAS_CONSTANT / MOLAR[name] * (1.5 if name == "Ar" else 2.5)
                 for name in dry) / dry_mass
    cv_w = 3 * GAS_CONSTANT / WATER_MOLAR
    extent = -np.log(1e-5)

    def air_integrand(x):
        height = profile.sol(x)[0]
        _, temperature, _, q, _ = state(x, height)
        dm = mass * np.exp(-x)
        return dm * np.asarray([(1 - q) * cv_dry * (temperature - 273.15),
                                q * cv_w * (temperature - 273.15),
                                phi(height, radius, gm)])

    terms, numerical_err = quad_vec(air_integrand, 0, extent, epsrel=1e-8)
    return {
        "dry_sensible_internal_J": terms[0], "vapor_sensible_internal_J": terms[1],
        "gravitational_J": terms[2], "quadrature_error_scale_J": numerical_err,
        "modeled_surface_pressure_Pa": pressure,
        "vapor_reference_offset_J": None, "condensate_mass_kg": None,
        "hypothetical_vapor_to_liquid_latent_enthalpy_scale_J":
            candidate["diagnostic_vapor_to_liquid_latent_scale_J"],
        "top_cap_unresolved_mass_kg": candidate["unresolved_top_cap_mass_kg"],
        "top_cap_energy_J": None,
    }


def audit(base, r25, scope_file):
    scope = read(scope_file)
    if scope["scope"] != CFG or scope["verdict"] != "PASS_R26_REFERENCE_COMPOSITION_PROPERTY_SCOPE_ONLY":
        raise ValueError("R26 property gate must pass first")
    cases = read(member(r25, "feasibility_v2.json", CONTRACT["R25_GitHub"][0]))["candidates"]
    selected = [r for r in cases if r["air"] == "PASS_CONDITIONAL_PRESSURE_RH_VAPOR"]
    authorized_layers = {r["candidate_id"] for r in scope["hydrostatic_strip"]}
    if len(cases) != 36 or len(selected) != 18 or len(authorized_layers) != 6:
        raise ValueError("R25 cohort is incomplete")

    def parent(n):
        roots = list((base / f"ARCANA_R6_T0_R{n}_DELIVERY_NEW01/extracted").iterdir())
        if len(roots) != 1:
            raise ValueError(f"R{n} parent ambiguous")
        return roots[0]

    r11, r12, r22 = map(parent, (11, 12, 22))
    r24 = read(HERE.parent / "r6_t0_r24/receipt.json")
    designs = {r["id"]: r for r in read(member(r22, "t0_review.json",
                r24["verified_parents"]["22"]["manifest_sha256"]))["alternatives"]}
    gravity = read(sealed(r12, "gravity_certificate.json", R12))
    radius, gm = gravity["R_reference_m"], gravity["GM_m3_s2"]
    bracket = read(sealed(r11, "geography/geography.json", R11))["shoreline_interval_m"]
    with np.load(sealed(r11, "geography/triangle_ledger.npz", R11)) as mesh:
        wet = mesh["ocean_elevation_known"].astype(bool)
        rock = mesh["rock_top_elevation_m"]
        if not (np.all(wet ^ mesh["land"].astype(bool)) and
                rock[wet].max() <= bracket[0] < bracket[1] <= rock[~wet].min()):
            raise ValueError("SOURCE ownership changed")
        floor, lookup = np.unique(rock[wet], return_inverse=True)
        weights = np.bincount(lookup, weights=mesh["solid_angle_sr"][wet])
    results = []
    for case in selected:
        design = designs[case["scenario"]]
        requires_root = case["candidate_id"] in authorized_layers
        pressure = case["moist_pressure_Pa"]
        if requires_root != (pressure < CFG["inherited_lower_Pa"]):
            raise ValueError("R26 pressure authorization mismatch")
        evaluator = lambda level: ocean(design["ocean"], level, floor, weights,
                                       radius, gm, case["SA_reference_g_kg"], pressure)
        target_w, target_s = case["liquid_kg"], case["solutes_kg"]
        datum = case["ocean"].get("solution", {}).get("sea_level_m")
        status = "RETAINED_R25_DATUM_ADDED_ENERGY_TERMS"
        if requires_root:
            lo, hi = bracket[0] + 1e-6, bracket[1] - 1e-6
            f = lambda level: evaluator(level)["water_kg"] / target_w - 1
            if f(lo) <= 0 <= f(hi):
                datum = brentq(f, lo, hi, xtol=1e-7)
                status = "PASS_R26_CONDITIONAL_LIQUID_STOCK_DATUM"
            else:
                status = "BLOCKED_FIXED_OWNER_BRACKET"
        liquid = evaluator(datum) if datum is not None else None
        if liquid:
            errors = [liquid["water_kg"] / target_w - 1, liquid["solutes_kg"] / target_s - 1]
            if not (bracket[0] < datum < bracket[1] and
                    max(map(abs, errors)) <= CFG["historical_stock_relative_tolerance"]):
                raise ValueError("Liquid stock or ownership mismatch")
            liquid["relative_stock_errors"] = errors
        reserved = case["ice_reserved_kg"]
        alternatives = {
            "floating": {"reserved_water_kg": reserved, "supported_wet_cells": None,
                         "displacement_m3": None, "salt_partition_kg": None, "load_Pa": None},
            "grounded": {"reserved_water_kg": reserved, "supported_land_cells": None,
                         "gravitational_energy_J": None, "load_Pa": None},
            "no_geographic_ice": {"geographic_ice_kg_proposed": 0.0,
                                  "alternative_unresolved_water_reserve_kg": reserved,
                                  "liquid_partition_committed": False, "phase_and_ownership": None},
        }
        results.append({"candidate_id": case["candidate_id"], "ocean_status": status,
                        "ocean": liquid, "air": atmosphere(case, design, radius, gm),
                        "cryosphere_review": alternatives, "ice_internal_energy_J": None,
                        "boundary_energy_J": None, "interface_pressure_work_J": None,
                        "combined_total_energy_J": None, "executed_transfer_kg": 0.0,
                        "admitted": False})
    return {"scope_certificate_sha256": hashlib.sha256(scope_file.read_bytes()).hexdigest(),
            "control_volume": "Static atmosphere, wet liquid, condensate and reserved ice in one fixed external gravity field; no planetary self-gravity or solved external forcing.",
            "potential_zero": "Newtonian potential offset at fixed R12 reference radius for both components",
            "reference_policy": "Air rigid-rotor sensible u relative to 273.15 K and no joined vapor offset; TEOS-10 liquid u = h - P/rho using absolute P. Store PV separately from u and boundary work.",
            "shoreline_bracket_m": bracket, "parent_counts": [6, 12, 48, 36],
            "canonical_state_selected": None, "joint_energy_admission": "BLOCKED", "rows": results}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "r25", "scope_certificate", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    report = audit(args.base, args.r25, args.scope_certificate)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
