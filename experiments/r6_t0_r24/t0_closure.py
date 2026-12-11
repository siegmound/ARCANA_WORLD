"""Static profile and fixed-stock inversions, with no planetary advance."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r23"))
from t0_check import MOLAR, R11, R12, gsw, ocean, sealed

CFG = json.loads((HERE / "contract.json").read_text())["t0"]
WATER_MOLAR = .01801528
GAS_CONSTANT = 8.31446261815324


def saturation(T):
    """Murphy–Koop saturation vapor pressure in Pa, with ice below triple point."""
    if T < 273.16:
        return np.exp(9.550426 - 5723.265 / T + 3.53068 * np.log(T) - .00728332 * T)
    return np.exp(54.842763 - 6763.22 / T - 4.210 * np.log(T) + .000367 * T
                  + np.tanh(.0415 * (T - 218.8)) * (53.878 - 1331.22 / T
                   - 9.44523 * np.log(T) + .014025 * T))


def air(scenario, witness, gravity, area):
    dry = witness["dry_mass_kg"]
    vapor = witness["vapor_kg"]
    p0 = gravity * (dry + vapor) / area
    m = witness["dry_molar_mass_kg_mol"]
    epsilon = WATER_MOLAR / m
    target = vapor / (dry + vapor)
    cfg = scenario["atm"]
    extent = -np.log(CFG["atmospheric_top_sigma"])
    cap = float(CFG["tropopause_floor_K"])

    def integrate(strength, saturated=False):
        def state(x, z):
            p = p0 * np.exp(-x)
            T = max(cap, cfg["surface_ref_K"] - cfg["lapse_K_km"] * z / 1000)
            rh = 1. if saturated else float(np.clip(cfg["initial_RH_ref"] + strength * (1 - np.exp(-x)), 0, 1))
            partial = rh * saturation(T)
            if not partial < p:
                raise ValueError("Saturation exceeds total pressure on modeled support")
            q = epsilon * partial / (p - (1 - epsilon) * partial)
            virtual = T * (1 + (1 / epsilon - 1) * q)
            return p, T, rh, q, virtual

        def tendencies(x, y):
            _, _, _, q, virtual = state(x, y[0])
            return [GAS_CONSTANT / m * virtual / gravity, q * np.exp(-x)]

        result = solve_ivp(tendencies, (0, extent), (0., 0.), rtol=2e-10,
                           atol=(1e-5, 1e-13), max_step=.08, dense_output=True)
        if not result.success:
            raise ValueError(result.message)
        return float(result.y[1, -1]), result, state

    k = CFG["humidity_shape_strength_limit"]
    lo, hi = integrate(-k)[0], integrate(k)[0]
    saturated = integrate(0., saturated=True)[0]
    # The omitted pressure cap is counted as dry in the conditional ledger.
    # An all-water cap gives an intentionally conservative sensitivity bound.
    cap_q_bound = CFG["atmospheric_top_sigma"]
    lapse = cfg["lapse_K_km"] / 1000
    dry_exponent = GAS_CONSTANT * lapse / (m * gravity)

    def capacity_integrand(x):
        # Moist virtual temperature cannot be below dry temperature at a
        # shared height and the lapse profile is non-increasing in height.
        hottest = max(cap, cfg["surface_ref_K"] * np.exp(-dry_exponent * x))
        p = p0 * np.exp(-x)
        partial = min(p, saturation(hottest))
        return np.exp(-x) * epsilon * partial / (p - (1 - epsilon) * partial)

    upper, integration_error = quad(capacity_integrand, 0, extent, epsabs=1e-12,
                                    points=[np.log(cfg["surface_ref_K"] / cap) / dry_exponent])
    upper += integration_error + cap_q_bound
    closed = lo <= target <= hi
    report = {
        "pressure_surface_Pa": p0, "dry_molar_mass_kg_mol": m,
        "mixed_dry_mole_fractions": {k: (v / MOLAR[k]) / (dry / m)
                                      for k, v in witness["gas_mass_kg"].items()},
        "target_column_q": target, "profile_q_bracket": [lo, hi],
        "saturated_diagnostic_column_q": saturated, "top_cap_q_worst_case": cap_q_bound,
        "dry_height_saturation_upper_bound_with_cap": upper,
        "unaccommodated_vapor_lower_bound_kg": max(0., target - upper) * (dry + vapor),
        "target_minus_saturated_diagnostic_kg": (target - saturated) * (dry + vapor),
        "condensed_water_kg": None, "latent_energy_J": None,
        "verdict": ("PASS_CONDITIONAL_MOIST_COLUMN" if closed else "FAIL_CONDITIONAL_PROFILE_CAPACITY"
                    if target > upper else "FAIL_CHOSEN_HUMIDITY_FAMILY"),
    }
    if closed:
        root = brentq(lambda strength: integrate(strength)[0] - target, -k, k, xtol=1e-9)
        q, profile, point = integrate(root)
        cap_mass = (dry + vapor) * cap_q_bound
        error = abs(q / target - 1)
        if error > CFG["closure_relative"]:
            raise ValueError("Column moisture root failed closure")
        profile_rows = [{"height_m": float(profile.sol(x)[0]),
                         "p_T_RH_q_Tvirtual": list(map(float, point(x, profile.sol(x)[0])))}
                        for x in np.linspace(0, extent, 17)]
        report.update(column_q=q, vapor_kg=q * (dry + vapor), dry_kg=(1 - q) * (dry + vapor),
                      vapor_relative_error=error, humidity_shape=root,
                      modeled_condensate_kg=0., modeled_latent_source_J=0.,
                      unresolved_top_cap_mass_kg=cap_mass, profile=profile_rows)
    return report


def liquid(profile, witness, father, bracket, floor, weights, R, GM, pressure):
    sa = witness["SA_reference_g_kg"]
    target_w = witness["liquid_kg"]
    target_s = father["solutes_kg"]

    def evaluate(level):
        return ocean(profile, level, floor, weights, R, GM, sa, pressure)

    lo, hi = bracket
    pad = 1e-6
    lo += pad
    hi -= pad
    a, b = evaluate(lo), evaluate(hi)
    signed = [a["water_kg"] / target_w - 1, b["water_kg"] / target_w - 1]
    result = {"inherited_datum_m": father["analytic_ocean"]["sea_level_m"], "bracket_residual": signed,
              "shoreline_open_interval_m": [lo - pad, hi + pad],
              "status": "BLOCKED_FIXED_OWNER_BRACKET"}
    if signed[0] <= 0 <= signed[1]:
        level = brentq(lambda z: evaluate(z)["water_kg"] / target_w - 1, lo, hi, xtol=1e-7)
        water = evaluate(level)
        errors = [water["water_kg"] / target_w - 1, water["solutes_kg"] / target_s - 1]
        if max(map(abs, errors)) > CFG["closure_relative"]:
            raise ValueError("Ocean stock inversion failed")
        result.update(status="PASS_CONDITIONAL_LIQUID_STOCK_DATUM", solution=water, relative_stock_errors=errors,
                      datum_shift_m=level - result["inherited_datum_m"])
    ice = witness["ice_kg"]
    # A sensitivity based on the R23 liquid density range and SOURCE wet area.
    rho_min, rho_max = witness["ocean_probe"]["density_range_kg_m3"]
    wet_area = witness["ocean_probe"]["wet_area_reference_m2"]
    result["ice_sensitivity"] = {
        "status": "UNKNOWN_THERMODYNAMIC_AND_GEOGRAPHIC_SUPPORT",
        "reserved_water_kg": ice,
        "pure_ice_volume_m3": ice / CFG["ice_density_kg_m3_sensitivity"],
        "fusion_heat_removal_J_at_reference": ice * CFG["water_fusion_J_kg_sensitivity"],
        "floating_displaced_volume_bounds_m3": [ice / rho_max, ice / rho_min],
        "uniform_wet_area_load_Pa": GM / R**2 * ice / wet_area,
        "uniform_wet_area_displacement_bounds_m": [ice / rho_max / wet_area, ice / rho_min / wet_area],
        "shelved_alternatives": ["Cold-region floating ice with brine/species rejection", "Grounded pure ice with land loading and runoff"],
        "salinity_partition_and_local_load": None,
    }
    return result


def factorial(rows, g, area):
    cases = []
    for row in rows:
        gas = row["gas_mass_kg"]
        n = sum(gas[name] / MOLAR[name] for name in MOLAR)
        original = row["CO2_ppm"] * 1e-6 * n
        for S in (1336.44, 1354.20):
            for ppm in (280, 1120):
                co2 = ppm * 1e-6 * n
                delta = co2 - original
                new = gas | {"CO2": co2 * MOLAR["CO2"], "O2": gas["O2"] - delta * MOLAR["O2"]}
                dry = sum(new.values())
                cases.append({"diagnostic_background": row["scenario"], "dossier": row["dossier"],
                              "stellar_flux_at_1_AU_W_m2": S, "CO2_ppm": ppm, "dry_species_kg": new,
                              "vapor_kg_fixed": row["vapor_kg"], "liquid_kg_fixed": row["liquid_kg"],
                              "ice_kg_fixed": row["ice_kg"], "new_dry_molar_mass_kg_mol": dry / n,
                              "carbon_from_mantle_accounting_only_kg": co2 * (MOLAR["CO2"] - MOLAR["O2"]),
                              "oxygen_in_CO2_kg": co2 * MOLAR["O2"],
                              "new_pressure_proxy_Pa": g * (dry + row["vapor_kg"]) / area,
                              "hydrostatic_profile": "Recompute after authorial humidity and temperature closure"})
    return cases


def audit(base, fair):
    r11, r12, r20, r22 = (next((base / f"ARCANA_R6_T0_R{n}_DELIVERY_NEW01/extracted").iterdir())
                           for n in (11, 12, 20, 22))
    source = lambda root, name: json.loads((root / name).read_text())
    old = source(r20, "T0_inputs.json")
    designs = {v["id"]: v for v in source(r22, "t0_review.json")["alternatives"]}
    fathers = {c["id"]: c for c in old["candidates"]}
    gravity = json.loads(sealed(r12, "gravity_certificate.json", R12).read_text())
    R, GM = gravity["R_reference_m"], gravity["GM_m3_s2"]
    g = GM / R**2
    area = 4 * np.pi * R**2
    bracket = json.loads(sealed(r11, "geography/geography.json", R11).read_text())["shoreline_interval_m"]
    with np.load(sealed(r11, "geography/triangle_ledger.npz", R11)) as mesh:
        wet = mesh["ocean_elevation_known"].astype(bool)
        rock = mesh["rock_top_elevation_m"]
        assert np.all(wet ^ mesh["land"].astype(bool))
        assert rock[wet].max() <= bracket[0] < bracket[1] <= rock[~wet].min()
        floor, lookup = np.unique(rock[wet], return_inverse=True)
        weights = np.bincount(lookup, weights=mesh["solid_angle_sr"][wet])
    assert gsw.__version__ == "3.6.23"
    cohort = source(fair, "t0_check.json")["witnesses"]
    assert len({(row["scenario"], row["dossier"]) for row in cohort}) == 12
    reports = []
    for witness in cohort:
        scenario = designs[witness["scenario"]]
        atmos = air(scenario, witness, g, area)
        water = liquid(scenario["ocean"], witness, fathers[witness["dossier"]], bracket,
                       floor, weights, R, GM, atmos["pressure_surface_Pa"])
        reports.append({"scenario": witness["scenario"], "dossier": witness["dossier"],
                        "atmosphere": atmos, "liquid_and_ice": water})
    return {"R14": "RATIFIED_CANDIDATE_REFERENCE", "T0_R_D": "CLOSED_1_OF_8", "selected": None,
            "accounting_witnesses": reports, "factorial_descriptors": factorial(cohort, g, area),
            "air_assumptions": "Thin shell at canonical reference g; dry ideal mixture; candidate lapse rate; 200 K floor; pressure-coordinate humidity; no horizontal terrain or condensate fit.",
            "ocean_assumptions": "Homogeneous reference composition; pressure is a global-area proxy; no geographic ice, displacement or load applied to the root.",
            "native_integrations": 0, "carbon_transfer_executed": False, "canonical_materialization": False}


if __name__ == "__main__":
    base, fair, target = map(Path, sys.argv[1:])
    report = audit(base, fair)
    with target.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
