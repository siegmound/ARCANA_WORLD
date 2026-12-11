"""Join the supported static water phases on the IAPWS triple-point reference."""
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad_vec
from scipy.optimize import brentq

from nemo_column import digest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r26"))
from energy import MOLAR, R12, WATER_MOLAR, column, gsw, member, read, sea_pressure, sealed

IAPWS_SHA = "9f0faa39a967d76fc5e5f95f61d922e135453192e02bf875d07242f13d6eaa55"
T_TRIPLE, P_TRIPLE = 273.16, 611.654771
SIGMA_TOP = 1e-5


def vapor_at(fluid, temperature, pressure):
    if not 200 <= temperature <= 300 or not 0 < pressure <= 3600:
        raise ValueError("Outside R27 dilute vapor envelope")
    ideal = pressure / (1000 * fluid.R * temperature)

    def residual(density):
        return fluid._Helmholtz(density, temperature)["P"] * 1000 / pressure - 1

    rho = ideal * brentq(lambda ratio: residual(ratio * ideal), .95, 1.05, xtol=2e-14)
    props = fluid._Helmholtz(rho, temperature)
    h = props["h"] * 1000
    if abs(residual(rho)) > 1e-11 or props["cv"] <= 0:
        raise ValueError("IAPWS vapor root or caloric stability")
    return h, h - pressure/rho, rho, h - temperature * 1000 * props["s"]


def reference(fluid, state, ice, sublimation):
    wl, wv = (state(T=T_TRIPLE, x=q) for q in (0, 1))
    wl_gsw = gsw.enthalpy_t_exact(0, .01, sea_pressure(P_TRIPLE))
    h, u, rho, mu = vapor_at(fluid, T_TRIPLE, P_TRIPLE)
    ref = ice(T_TRIPLE, P_TRIPLE / 1e6)
    hi = float(gsw.enthalpy_ice(.01, sea_pressure(P_TRIPLE)))
    ui = float(gsw.internal_energy_ice(.01, sea_pressure(P_TRIPLE)))
    gi = float(gsw.chem_potential_water_ice(.01, sea_pressure(P_TRIPLE)))
    res = [abs(wl.u * 1000), abs(wl.h * 1000 - wl_gsw), abs(h - wv.h*1000),
           abs(u - wv.u*1000), abs(mu - gi), abs(hi - 1000*ref["h"]),
           abs(ui - 1000*ref["u"]), abs(gi - 1000*ref["g"]),
           abs(ui - (hi - P_TRIPLE/gsw.rho_ice(.01, sea_pressure(P_TRIPLE))))]
    if max(res) > 1e-3 or abs(sublimation(250)*1e6 - 76.0127) > .001:
        raise ValueError(f"Reference, unit or sublimation mismatch {res}")
    return {"T_K": T_TRIPLE, "P_Pa": P_TRIPLE, "liquid_u_J_kg": wl.u * 1000,
            "vapor_h_J_kg": h, "vapor_u_J_kg": u, "vapor_density_kg_m3": rho,
            "ice_h_J_kg": hi, "ice_u_J_kg": ui, "shared_water_mu_J_kg": mu,
            "vapor_minus_liquid_h_J_kg": h-wl.h*1000,
            "vapor_minus_liquid_u_J_kg": u-wl.u*1000,
            "liquid_minus_ice_h_J_kg": wl.h*1000-hi,
            "liquid_minus_ice_u_J_kg": wl.u*1000-ui, "largest_check_residual_J_kg": max(res)}


def saline_freezing(candidate, t, pressure, ice):
    sa = candidate["SA_reference_g_kg"]
    p = sea_pressure(pressure)
    tf = float(gsw.t_freezing(sa, p, 0.))
    mu_l = float(1000 * gsw.chem_potential_water_t_exact(sa, tf, p))
    mu_i = float(gsw.chem_potential_water_ice(tf, p))
    h_partial = mu_l - (tf + 273.15) * 1000 * gsw.t_deriv_chem_potential_water_t_exact(sa, tf, p)
    hi = gsw.enthalpy_ice(tf, p)
    ui = gsw.internal_energy_ice(tf, p)
    vbar = 1000 * (gsw.chem_potential_water_t_exact(sa, tf, p + 1e-3)
                  - gsw.chem_potential_water_t_exact(sa, tf, p - 1e-3)) / 20
    ui_residual = abs(ui - hi + pressure / gsw.rho_ice(tf, p))
    independent = abs(hi - 1000*ice(tf + 273.15, pressure/1e6)["h"])
    if abs(mu_l-mu_i) > 1e-5 or ui_residual > 1e-7 or independent > 1e-3 or not 0 < vbar < .002:
        raise ValueError("Saline freezing or PV consistency check failed")
    return {"SA_reference_g_kg": sa, "liquid_surface_temperature_K": t, "P_Pa": pressure,
            "freezing_temperature_K": tf + 273.15, "mu_water_minus_ice_J_kg": mu_l-mu_i,
            "partial_water_liquid_minus_ice_h_J_kg": h_partial-hi,
            "partial_water_liquid_minus_ice_u_J_kg": h_partial-pressure*vbar-ui,
            "partial_volume_m3_per_kg": vbar, "ice_PV_residual_J_kg": ui_residual,
            "independent_ice_h_residual_J_kg": independent}


def audit(work, parent):
    package = work / "iapws"
    if digest(package / "iapws-1.5.4.tar.gz") != IAPWS_SHA or gsw.__version__ != "3.6.23":
        raise ValueError("Thermodynamic provider identity mismatch")
    sys.path.insert(0, str(package / "iapws-1.5.4"))
    from iapws import IAPWS95, _Ice
    from iapws._iapws import _Sublimation_Pressure

    fluid = IAPWS95()
    ref = reference(fluid, IAPWS95, _Ice, _Sublimation_Pressure)
    base = work.parents[1]
    contract = read(HERE.parent / "r6_t0_r26/contract.json")
    r25 = next((base / "ARCANA_R6_T0_R25_DELIVERY_NEW01/github-remote-restore").iterdir())
    cases = read(member(r25, "feasibility_v2.json", contract["R25_GitHub"][0]))["candidates"]
    selected = {c["candidate_id"]: c for c in cases if c["air"] == "PASS_CONDITIONAL_PRESSURE_RH_VAPOR"}
    r22 = next((base / "ARCANA_R6_T0_R22_DELIVERY_NEW01/extracted").iterdir())
    r24 = read(HERE.parent / "r6_t0_r24/receipt.json")
    designs = {r["id"]: r for r in read(member(r22, "t0_review.json",
                r24["verified_parents"]["22"]["manifest_sha256"]))["alternatives"]}
    r12 = next((base / "ARCANA_R6_T0_R12_DELIVERY_NEW01/extracted").iterdir())
    gravity = read(sealed(r12, "gravity_certificate.json", R12))
    radius, gm = gravity["R_reference_m"], gravity["GM_m3_s2"]
    parent_energy = read(parent / "energy.json")
    assert len(cases) == 36 and len(selected) == len(parent_energy["rows"]) == 18

    results = []
    for row in parent_energy["rows"]:
        candidate = selected[row["candidate_id"]]
        design = designs[candidate["scenario"]]
        stock = candidate["dry_species_kg"]
        if set(stock) != {"N2", "O2", "Ar", "CO2"}:
            raise ValueError("Dry mixture authority changed")
        dry = sum(stock.values())
        mass = dry + candidate["vapor_kg"]
        moles = {name: kg / MOLAR[name] for name, kg in stock.items()}
        eps = WATER_MOLAR * sum(moles.values())/dry
        vapor, pressure, profile, state = column({"dry_mass_kg": dry, "dry_molar_mass_kg_mol": dry/sum(moles.values())},
            design["atm"], candidate["lapse_K_km"], candidate["vapor_kg"], gm/radius**2, 4*np.pi*radius**2,
            candidate["isothermal_base_depth_m"])
        if abs(pressure / candidate["moist_pressure_Pa"] - 1) > 1e-12 or abs(vapor/candidate["vapor_kg"]-1)>1e-8:
            raise ValueError("Inherited profile identity mismatch")
        t_range, p_range, ratio = [float("inf"), 0.], [float("inf"), 0.], [0., 0.]

        def integrand(x):
            p, temperature, _, q, _ = state(x, profile.sol(x)[0])
            pv = p*q/(eps+(1-eps)*q)
            h, u, rho, _ = vapor_at(fluid, temperature, pv)
            n = mass*np.exp(-x)*q
            for values, value in ((t_range, temperature), (p_range, pv)):
                values[0], values[1] = min(values[0], value), max(values[1], value)
            ratio[0] = max(ratio[0], pv/p)
            if temperature < T_TRIPLE:
                ratio[1] = max(ratio[1], pv / (_Sublimation_Pressure(temperature)*1e6))
            ideal_pv_per_kg = 1000*fluid.R*temperature
            return n * np.array([1., h, u, pv/rho, abs(pv/rho-ideal_pv_per_kg)])

        extent = -np.log(SIGMA_TOP)
        integrand(0.)
        integrand(extent)
        breakpoints = []
        targets = [candidate["isothermal_base_depth_m"]]
        lapse = candidate["lapse_K_km"]
        if lapse > 0:
            targets += [targets[0] + (design["atm"]["surface_ref_K"]-t)*1000/lapse for t in (T_TRIPLE, 200.)]
        top = profile.sol(extent)[0]
        for height in targets:
            if 0 < height < top:
                breakpoints.append(brentq(lambda x: profile.sol(x)[0]-height, 0, extent))
        integrated, err = quad_vec(integrand, 0, extent, epsrel=3e-10, points=breakpoints)
        m, h, u, pv_integral, pure_nonideal_pv = integrated
        stock_relative_difference = m/candidate["vapor_kg"]-1
        if abs(stock_relative_difference)>5e-8 or abs((h-u-pv_integral)/u)>1e-12 or err/abs(u)>2e-8 or ratio[1]>1.:
            raise ValueError(f"{row['candidate_id']}: {m/vapor-1=}, {abs((h-u-pv_integral)/u)=}, {err/abs(u)=}, {ratio=}")
        # Integrate the specific properties on the inherited shape and apply
        # them to the published stock. Record the independent mass difference.
        scale = candidate["vapor_kg"]/m
        h, u, pv_integral, pure_nonideal_pv = (value*scale for value in (h, u, pv_integral, pure_nonideal_pv))
        liquid, air = row["ocean"], row["air"]
        subtotal = (liquid["internal_energy_J"]+liquid["gravitational_energy_J"]+
                    u+air["dry_sensible_internal_J"]+air["gravitational_J"])
        results.append({"candidate_id": row["candidate_id"], "dry_mole_fraction": {
                         key: value/sum(moles.values()) for key,value in moles.items()},
                        "vapor_T_range_K": t_range, "vapor_partial_pressure_Pa": p_range,
                        "max_water_mole_fraction": ratio[0], "max_ice_saturation_ratio": ratio[1],
                        "vapor_kg": candidate["vapor_kg"], "independent_profile_vapor_kg": m,
                        "profile_stock_relative_difference": stock_relative_difference,
                        "vapor_energy_stock_normalization": scale, "vapor_h_J": h, "vapor_u_J": u, "vapor_PV_J": pv_integral,
                        "pure_vapor_nonideal_PV_sensitivity_J": pure_nonideal_pv,
                        "numerical_error_scale_J": err*scale, "liquid_u_J": liquid["internal_energy_J"],
                        "dry_rigid_rotor_sensible_u_J": air["dry_sensible_internal_J"],
                        "resolved_gravitational_J": liquid["gravitational_energy_J"]+air["gravitational_J"],
                        "conditional_resolved_subtotal_J": subtotal,
                        "saline_freezing": saline_freezing(candidate, design["ocean"]["surface_K"], pressure, _Ice),
                        "cryosphere_review": row["cryosphere_review"], "top_cap_mass_kg": air["top_cap_unresolved_mass_kg"],
                        "top_cap_energy_J": None, "ice_energy_J": None, "condensate_energy_J": None,
                        "boundary_energy_J": None, "total_energy_J": None, "executed_transfer_kg": 0.})
    return {"verdict": "PASS_R27_CONDITIONAL_PHASE_REFERENCE_ONLY", "reference": ref, "rows": results,
            "static_total": "BLOCKED", "counts_preserved": {"conditional": 18, "dossiers": 6,
                                                              "witnesses": 12, "factorial_descriptors": 48},
            "authority": {"IAPWS_95": "https://iapws.org/technical-guidance/release/IAPWS-95",
                          "R10_06": "https://iapws.org/technical-guidance/release/Ice-2009",
                          "R13_08": "https://iapws.org/technical-guidance/release/Seawater",
                          "G8_10": "https://iapws.org/technical-guidance/release/SeaAir"},
            "provider": {"GSW": gsw.__version__, "IAPWS95_source_sha256": IAPWS_SHA,
                         "IAPWS95_release": "https://pypi.org/project/iapws/1.5.4/"},
            "applicability": {"G8_10": "Standard dry-air background outside ARCANA mixture authority.",
                              "IAPWS95": "Pure water vapor evaluated at its ideal-mixture partial pressure; cross-virial energy remains unknown.",
                              "R10_06": "Ice Ih reference and equilibrium checks only; geographic/thermal ice support remains unknown.",
                              "R13_08_GSW": "Existing R26 Reference-Composition liquid properties and integrals, plus local freezing joins.",
                              "dry": "Retained fixed-species rigid-rotor sensitivity with zero at 273.15 K, separately from water reference.",
                              "uncertainty": "Quadrature and reference tolerances are numerical. Pure constituent vapor applies in the dilute profile. Mixing, dry caloric model, cap, condensate, ice and external heat/work uncertainties remain unbounded."}}


if __name__ == "__main__":
    work, parent, target = map(Path, sys.argv[1:])
    report = audit(work, parent)
    with target.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
