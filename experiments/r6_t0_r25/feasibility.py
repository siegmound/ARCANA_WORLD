"""Reclose two versioned static T0 candidate families using the R24 support."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r24"))
from t0_closure import (GAS_CONSTANT, WATER_MOLAR, R11, R12, gsw, liquid,
                       saturation, sealed)
from t0_check import sea_pressure

CONTRACT = json.loads((HERE / "contract.json").read_text())
CFG = CONTRACT["t0"]


def read(path):
    return json.loads(path.read_text())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def member(root, name, pin=None):
    manifest = root / "MANIFEST.json"
    if pin and sha(manifest) != pin:
        raise ValueError(f"Manifest identity mismatch for {root.name}")
    path = root / name
    if sha(path) != read(manifest)["files"][name]:
        raise ValueError(f"Member identity mismatch for {name}")
    return path


def column(witness, atmosphere, lapse, vapor, gravity, area, layer_m=0.):
    mass = witness["dry_mass_kg"] + vapor
    pressure = gravity * mass / area
    dry_molar_mass = witness["dry_molar_mass_kg_mol"]
    epsilon = WATER_MOLAR / dry_molar_mass
    extent = -np.log(CFG["sigma_top"])

    def state(x, height):
        sigma = np.exp(-x)
        p = pressure * sigma
        temperature = max(CFG["floor_K"], atmosphere["surface_ref_K"] - lapse * max(0., height - layer_m) / 1000)
        rh = atmosphere["initial_RH_ref"] * sigma**CFG["rh_sigma_exponent"]
        partial = rh * saturation(temperature)
        if not (0 <= rh <= 1 and 0 <= partial < p):
            raise ValueError("Invalid atmospheric pressure or saturation support")
        q = epsilon * partial / (p - (1 - epsilon) * partial)
        virtual = temperature * (1 + (1 / epsilon - 1) * q)
        return p, temperature, rh, q, virtual

    def tendencies(x, y):
        _, _, _, q, virtual = state(x, y[0])
        return (GAS_CONSTANT / dry_molar_mass * virtual / gravity, q * np.exp(-x))

    profile = solve_ivp(tendencies, (0, extent), (0., 0.), rtol=2e-10,
                        atol=(1e-5, 1e-13), max_step=.08, dense_output=True)
    if not profile.success:
        raise ValueError(profile.message)
    return mass * profile.y[1, -1], pressure, profile, state


def pair(witness, design, father, inherited, geometry):
    bracket, floor, weights, radius, gm = geometry
    gravity = gm / radius**2
    area = 4 * np.pi * radius**2
    atmosphere = design["atm"]
    parent_lapse = atmosphere["lapse_K_km"]
    parent_vapor = witness["vapor_kg"]
    area_pressure = lambda lapse, stock: column(witness, atmosphere, lapse, stock, gravity, area)[0]
    reduced_vapor = brentq(lambda v: (area_pressure(parent_lapse, v) - v) / parent_vapor,
                           0, parent_vapor, xtol=1.0)
    min_lapse = CFG["path_B_min_lapse_K_km"]
    lower = area_pressure(min_lapse, parent_vapor)
    upper = area_pressure(parent_lapse, parent_vapor)
    lapse = None
    if lower >= parent_vapor >= upper:
        lapse = brentq(lambda rate: (area_pressure(rate, parent_vapor) - parent_vapor) / parent_vapor,
                       min_lapse, parent_lapse, xtol=1e-10)

    max_depth = CFG["path_B_v2"]["max_isothermal_base_depth_m"]
    def layered_vapor(depth):
        return column(witness, atmosphere, parent_lapse, parent_vapor,
                      gravity, area, depth)[0]

    layered_upper = layered_vapor(max_depth)
    layer = None
    if upper <= parent_vapor <= layered_upper:
        layer = brentq(lambda depth: (layered_vapor(depth) - parent_vapor) / parent_vapor,
                       0., max_depth, xtol=1e-6)

    trials = [
        ("v1", "A", parent_lapse, reduced_vapor, 0., None),
        ("v1", "B", lapse, parent_vapor, 0., [upper, lower]),
        ("v2", "B", parent_lapse, parent_vapor, layer, [upper, layered_upper]),
    ]
    results = []
    for version, path, rate, vapor, depth, bound in trials:
        row = {
            "candidate_id": f"R25-{version}-{path}-{witness['scenario']}-{witness['dossier']}",
            "scenario": witness["scenario"], "dossier": witness["dossier"], "path": path,
            "version": version,
            "joint_verdict": "BLOCKED_PHYSICAL_ADMISSION",
            "boundary_energy_J": None, "ice_geography_displacement_load": None,
        }
        if rate is None or depth is None:
            row.update(air="FAIL_CONDITIONAL_THERMAL_BRACKET",
                       modeled_vapor_bracket_kg=bound, vapor_target_kg=parent_vapor,
                       liquid_kg=witness["liquid_kg"], ice_reserved_kg=witness["ice_kg"],
                       solutes_kg=father["solutes_kg"],
                       moist_pressure_Pa=witness["area_pressure_proxy_Pa"],
                       ocean={"status": "BLOCKED_AIR_ADMISSION_NO_JOINT_DATUM"},
                       ice="UNKNOWN_GEOGRAPHY_PHASE_ENERGY_AND_LOADING",
                       energy="UNKNOWN_COMBINED_ENERGY_CLOSURE")
            results.append(row)
            continue
        found, pressure, profile, state = column(witness, atmosphere, rate, vapor, gravity, area, depth)
        parent_liquid = witness["liquid_kg"]
        ice = witness["ice_kg"]
        redistribution = parent_vapor - vapor
        liquid_stock = parent_liquid + redistribution
        solute = father["solutes_kg"]
        sa = 1000 * solute / (solute + liquid_stock)
        ocean_input = witness | {"liquid_kg": liquid_stock, "SA_reference_g_kg": sa}
        # Retain the R23/R24 GSW integration envelope. The inherited lower
        # pressure check is a qualified contract boundary for this adapter.
        if sea_pressure(pressure) < -.2:
            ocean = {"status": "BLOCKED_GSW_INHERITED_PRESSURE_ENVELOPE",
                     "sea_surface_pressure_dbar": sea_pressure(pressure),
                     "inherited_lower_pressure_dbar": -.2,
                     "shoreline_open_interval_m": bracket}
        else:
            ocean = liquid(design["ocean"], ocean_input, father, bracket,
                           floor, weights, radius, gm, pressure)
        liquid_result = ocean.get("solution")
        relative_error = (found - vapor) / vapor
        water_error = (vapor + liquid_stock + ice) / (parent_vapor + parent_liquid + ice) - 1
        if max(abs(relative_error), abs(water_error)) > CFG["relative_closure"]:
            raise ValueError("Candidate water inventory does not close")
        profiles = []
        for x in np.linspace(0, -np.log(CFG["sigma_top"]), 21):
            height = float(profile.sol(x)[0])
            profiles.append([height, *map(float, state(x, height))])
        row.update(
            air="PASS_CONDITIONAL_PRESSURE_RH_VAPOR", lapse_K_km=rate, isothermal_base_depth_m=depth,
            air_profile_columns=["height_m", "pressure_Pa", "temperature_K", "RH", "specific_humidity", "virtual_temperature_K"],
            air_profile=profiles, moist_pressure_Pa=pressure, vapor_relative_error=relative_error,
            dry_species_kg=witness["gas_mass_kg"], water_stock_relative_error=water_error,
            vapor_kg=vapor, liquid_kg=liquid_stock, ice_reserved_kg=ice,
            represented_condensate_kg=0.0, unresolved_physical_condensate_kg=None,
            unresolved_top_cap_mass_kg=(witness["dry_mass_kg"] + vapor) * CFG["sigma_top"],
            modeled_top_cap_vapor_kg=0.0,
            redistribution_vapor_to_candidate_liquid_kg=redistribution,
            executed_transfer_kg=0.0, solutes_kg=solute, SA_reference_g_kg=sa,
            ocean=ocean, ice="UNKNOWN_GEOGRAPHY_PHASE_ENERGY_AND_LOADING",
            energy="UNKNOWN_COMBINED_ENERGY_CLOSURE",
            diagnostic_vapor_to_liquid_latent_scale_J=redistribution * CFG["latent_reference_J_kg"],
            liquid_enthalpy_delta_from_R24_J=(None if liquid_result is None else
                liquid_result["liquid_enthalpy_J_TEOS10_reference"]
                - inherited["liquid_and_ice"]["solution"]["liquid_enthalpy_J_TEOS10_reference"]),
        )
        results.append(row)
    return results


def audit(base, fair):
    def parent(n):
        roots = list((base / f"ARCANA_R6_T0_R{n}_DELIVERY_NEW01/extracted").iterdir())
        if len(roots) != 1:
            raise ValueError(f"Expected one R{n} parent root")
        return roots[0]

    r11, r12, r20, r22, r23 = map(parent, (11, 12, 20, 22, 23))
    r24_pin = CONTRACT["R24_fair"]["manifest_sha256"]
    r24_receipt = read(HERE.parent / "r6_t0_r24/receipt.json")
    r23_pin = r24_receipt["verified_baseline"]["r23_fair"]["manifest_sha256"]
    father_rows = read(member(r20, "T0_inputs.json",
                       r24_receipt["verified_parents"]["20"]["manifest_sha256"]))["candidates"]
    designs = read(member(r22, "t0_review.json",
                   r24_receipt["verified_parents"]["22"]["manifest_sha256"]))["alternatives"]
    r24 = read(member(fair, "t0_capacity.json", r24_pin))
    witnesses = read(member(r23, "t0_check.json", r23_pin))["witnesses"]
    gravity = read(sealed(r12, "gravity_certificate.json", R12))
    bracket = read(sealed(r11, "geography/geography.json", R11))["shoreline_interval_m"]
    with np.load(sealed(r11, "geography/triangle_ledger.npz", R11)) as mesh:
        wet = mesh["ocean_elevation_known"].astype(bool)
        rock = mesh["rock_top_elevation_m"]
        if not np.all(wet ^ mesh["land"].astype(bool)) or not (
                rock[wet].max() <= bracket[0] < bracket[1] <= rock[~wet].min()):
            raise ValueError("Unbound or changed SOURCE ownership")
        floor, lookup = np.unique(rock[wet], return_inverse=True)
        weights = np.bincount(lookup, weights=mesh["solid_angle_sr"][wet])
    geometry = bracket, floor, weights, gravity["R_reference_m"], gravity["GM_m3_s2"]
    by_design = {row["id"]: row for row in designs}
    by_father = {row["id"]: row for row in father_rows}
    key = lambda row: (row["scenario"], row["dossier"])
    by_inherited = {key(row): row for row in r24["accounting_witnesses"]}
    if ({key(row) for row in witnesses} != set(by_inherited) or len(witnesses) != 12
            or len(r24["factorial_descriptors"]) != 48 or gsw.__version__ != "3.6.23"):
        raise ValueError("Unbound parent witness, descriptor or GSW identity")
    rows = [candidate for w in witnesses for candidate in pair(
        w, by_design[w["scenario"]], by_father[w["dossier"]], by_inherited[key(w)], geometry)]
    return {"selected": None, "T0_R_D": "CLOSED_1_OF_8", "native_integrations": 0,
            "canonical_materialization": False, "parent_counts": [6, 12, 48], "candidates": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("fair_r24", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    report = audit(args.base, args.fair_r24)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
