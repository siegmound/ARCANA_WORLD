"""Qualify a bounded local extension of the R23 Gibbs seawater adapter."""
import argparse
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad, solve_ivp

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r24"))
from t0_closure import saturation
from t0_check import gsw, properties, sea_pressure

CONTRACT = json.loads((HERE / "contract.json").read_text())
CFG = CONTRACT["property_scope"]
FLOOR = CFG["certified_minimum_Pa"]
OLD = CFG["inherited_lower_Pa"]
STANDARD = 101325.0


def low_pressure_property(sa, temperature, pressure):
    sa, temperature, pressure = np.broadcast_arrays(sa, temperature, pressure)
    lower = pressure < OLD
    tlo, thi = CFG["new_scope_temperature_K"]
    slo, shi = CFG["new_scope_reference_salinity_g_kg"]
    allowed = ((pressure >= FLOOR) & (temperature >= tlo) & (temperature <= thi)
               & (sa >= slo) & (sa <= shi))
    if np.any(lower & ~allowed):
        raise ValueError("Outside R26 low-pressure property envelope")
    return properties(sa, temperature, pressure)


def point(sa, temperature, pressure):
    p = sea_pressure(pressure)
    t = temperature - 273.15
    rho, h = properties(sa, temperature, pressure)
    gp = gsw.gibbs(0, 0, 1, sa, t, p)
    gpp = gsw.gibbs(0, 0, 2, sa, t, p)
    gtp = gsw.gibbs(0, 1, 1, sa, t, p)
    cp = -temperature * gsw.gibbs(0, 2, 0, sa, t, p)
    kappa = -gpp / gp
    alpha = gtp / gp
    tf = gsw.t_freezing(sa, p, 0.)
    # Seawater chemical potential is J/g and ice chemical potential is J/kg.
    equilibr = (1000 * gsw.chem_potential_water_t_exact(sa, tf, p)
                - gsw.chem_potential_water_ice(tf, p))
    h_derived = gsw.gibbs(0, 0, 0, sa, t, p) - temperature * gsw.gibbs(0, 1, 0, sa, t, p)
    if not (rho > 1000 and cp > 0 and kappa > 0 and t > tf
            and pressure > saturation(temperature)
            and abs(equilibr) < 1e-5 and abs(h_derived - h) < 1e-8
            and abs(rho * gp - 1) < 1e-12):
        raise ValueError("Unstable or inconsistent exact Gibbs property")
    drho_dp = (properties(sa, temperature, pressure + 10)[0]
               - properties(sa, temperature, pressure - 10)[0]) / 20
    drho_dt = (properties(sa, temperature + .001, pressure)[0]
               - properties(sa, temperature - .001, pressure)[0]) / .002
    dh_dt = (properties(sa, temperature + .001, pressure)[1]
             - properties(sa, temperature - .001, pressure)[1]) / .002
    residuals = [drho_dp / (rho * kappa) - 1,
                 drho_dt / (-rho * alpha) - 1, dh_dt / cp - 1]
    if max(map(abs, residuals)) > 2e-6:
        raise ValueError("Exact Gibbs finite-difference mismatch")
    return {"SA_g_kg": sa, "T_K": temperature, "P_Pa": pressure, "p_dbar": p,
            "rho_kg_m3": rho, "enthalpy_J_kg": h, "isothermal_compressibility_Pa_inv": kappa,
            "expansion_K_inv": alpha, "cp_J_kg_K": cp, "freezing_K": tf + 273.15,
            "freezing_chemical_residual_J_kg": equilibr, "derivative_relative_errors": residuals}


def audit(candidates):
    if gsw.__version__ != CFG["GSW"]:
        raise ValueError("Wrong GSW wheel")
    cool = [r for r in candidates if r["path"] == "A" and r["scenario"] == "cool_solar_analogue"]
    if len(cool) != 6:
        raise ValueError("Missing R25 cool cohort")
    # IAPWS R13-08 Table 8a uses the IAPWS-95 water part, independently of
    # the GSW IAPWS-09 Gibbs fit. Constants below are the printed reference values.
    sa = 35.16504
    ref = np.array([gsw.gibbs(0, 0, 1, sa, 0., 0.),
                    gsw.gibbs(0, 0, 2, sa, 0., 0.), gsw.enthalpy_t_exact(sa, 0., 0.)])
    expected = np.array([.972661217e-3, -.450775377e-12, 0.])
    # Different pure-water fits share a convention and exhibit a small
    # numerical offset near the zero of the seawater enthalpy reference.
    reference_tolerances = [5e-10, 2e-16, 1e-3]
    if not np.all(abs(ref - expected) < reference_tolerances):
        raise ValueError("IAPWS-95/GSW reference check")
    pressures = sorted({FLOOR, OLD - .1, OLD, OLD + .1, STANDARD, *(r["moist_pressure_Pa"] for r in cool)})
    salinities = sorted({*CFG["new_scope_reference_salinity_g_kg"], *(r["SA_reference_g_kg"] for r in cool)})
    points = [point(s, t, p) for s in salinities for t in CFG["new_scope_temperature_K"] for p in pressures]
    continuity = []
    for sa in salinities:
        def density_and_h(pressure):
            return np.asarray(low_pressure_property(sa, 283., pressure))
        left = (density_and_h(OLD) - density_and_h(OLD - 1.))
        right = (density_and_h(OLD + 1.) - density_and_h(OLD))
        error = abs(left / right - 1).max()
        if error > 2e-6:
            raise ValueError("Discontinuous inherited pressure boundary")
        continuity.append(error)
    # Independent quadrature of the hydrostatic pressure-space thickness and
    # mass versus a depth ODE across the entire newly admitted pressure strip.
    slab = []
    for r in cool:
        sa, p0 = r["SA_reference_g_kg"], r["moist_pressure_Pa"]
        gravity = 9.82
        def density(p):
            return float(low_pressure_property(sa, 283., p)[0])
        depth = quad(lambda p: 1. / (gravity * density(p)), p0, OLD, epsabs=1e-13)[0]
        ode = solve_ivp(lambda _, y: [gravity * density(y[0]), density(y[0])],
                        (0., depth), [p0, 0.], rtol=2e-13, atol=1e-13, max_step=depth / 8)
        error = abs(ode.y[0, -1] - OLD) / (OLD - p0)
        mass_error = abs(ode.y[1, -1] * gravity / (OLD - p0) - 1)
        if not ode.success or max(error, mass_error) > CFG["hydrostatic_and_quadrature_relative_tolerance"]:
            raise ValueError("Low-pressure hydrostatic consistency")
        slab.append({"candidate_id": r["candidate_id"], "thickness_m": depth,
                     "relative_pressure_increment_error": error, "relative_mass_error": mass_error})
    return {"verdict": "PASS_R26_REFERENCE_COMPOSITION_PROPERTY_SCOPE_ONLY",
            "scope": CFG, "IAPWS_table_8a_observed": ref.tolist(), "IAPWS_table_8a_reference": expected.tolist(),
            "IAPWS_table_8a_tolerances": reference_tolerances,
            "near_ambient_uncertainty_is_not_stock_tolerance": True,
            "maximum_boundary_slope_relative_jump": max(continuity),
            "properties": points, "hydrostatic_strip": slab}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("r25_candidates", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = audit(json.loads(args.r25_candidates.read_text())["candidates"])
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
