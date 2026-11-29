"""Guarded EOS evaluation and independent static shell-balance postflight."""
import math
import time

import numpy as np
from scipy.integrate import solve_ivp

from admission import CONTRACT, load, preflight, within

CONFIG = load(CONTRACT)
G = 6.67430e-11

class GuardedEOS:
    def __init__(self, evaluate, domain, budget=None):
        self.evaluate = evaluate
        self.domain = domain
        self.budget = budget if budget is not None else new_budget()

    def __call__(self, p_pa, t_k, composition_id):
        if self.budget["remaining"] == 0 or time.monotonic() >= self.budget["deadline"]:
            raise ValueError("EOS_BUDGET")
        point = dict(p_pa=p_pa, t_k=t_k, composition_id=composition_id)
        if not within(point, self.domain):
            raise ValueError("EOS_OUTSIDE_CERTIFIED_DOMAIN")
        self.budget["remaining"] -= 1
        values = self.evaluate(**point)
        if not all(math.isfinite(values[k]) and values[k] > 0 for k in ("rho", "cp", "kt")):
            raise ValueError("NONPHYSICAL_EOS")
        return values

def new_budget():
    return dict(remaining=CONFIG["budgets"]["eos_calls_max_per_solve"],
                deadline=time.monotonic()+CONFIG["budgets"]["radial_seconds_max"])

# Registry entries may only be added after the provider qualification is sealed.
PROVIDERS = {}

def launch(root, state, points):
    verdict = preflight("T0-R", root, state, points)
    if not verdict["preflight_pass"]:
        return dict(verdict, radial_calls=0)
    payload = state["payload"]
    bindings = payload["layers"]
    if any(row["provider_id"] not in PROVIDERS for row in bindings):
        return dict(verdict, radial_calls=0, stop="NO_STATE_BOUND_RADIAL_DISPATCH")
    rows = []
    for count in (32,64):
        budget = new_budget()
        variables = (payload["central_pressure_pa"],0.)
        inner = 0.
        shells = []
        for layer in bindings:
            evaluate, qualified = PROVIDERS[layer["provider_id"]]
            eos = GuardedEOS(evaluate, qualified, budget)
            outer = layer["r_outer_m"]
            if outer <= inner:
                raise ValueError("LAYER_ORDER")
            temperature = lambda r: np.interp(r,[inner,outer],layer["temperature_limits_k"])
            composition = layer["composition_id"]

            def rhs(r, y):
                p, m = y
                rho = eos(p,temperature(r),composition)["rho"]
                return (-G*m*rho/r**2 if r else 0.,4*math.pi*r*r*rho)

            ends = np.linspace(inner,outer,count+1)
            trajectory = solve_ivp(rhs,(inner,outer),variables,rtol=1e-9,
                                   atol=(1e-3,1e-6),max_step=(outer-inner)/count,
                                   dense_output=True)
            if not trajectory.success:
                raise ValueError("RADIAL_IVP")
            values = trajectory.sol(ends)
            midpoints = (ends[:-1]+ends[1:])/2
            for j,(r, mid) in enumerate(zip(ends[1:],midpoints,strict=True)):
                p = float(trajectory.sol(mid)[0])
                shells.append(dict(r_outer_m=float(r),
                                   rho_kg_m3=eos(p,temperature(mid),composition)["rho"],
                                   p_inner_pa=float(values[0,j]),p_outer_pa=float(values[0,j+1])))
            variables = trajectory.y[:,-1]
            inner = outer
        rows.append(shells)
    return dict(verdict,radial_calls=2,profiles=rows,
                postflight=postflight(*rows,payload["targets"],{}), admitted=False)

def postflight(coarse, fine, targets, independent_coverage):
    """Reintegrate shell means with spherical volumes and midpoint gravity.

    Adequacy of quadrature is separately checked against a refined mesh.
    Phase boundaries, sensitivity and elemental residuals need their own
    evidence since density/radius consistency cannot establish them.
    """
    def evaluate(shells):
        m = r = 0.0
        drops = []
        for row in shells:
            outer, rho = row["r_outer_m"], row["rho_kg_m3"]
            if not (math.isfinite(outer) and math.isfinite(rho) and outer > r and rho > 0):
                raise ValueError("SHELL_GEOMETRY_OR_DENSITY")
            mid = (r + outer) / 2
            m_mid = m + (4 * math.pi / 3) * rho * (mid**3 - r**3)
            m += (4 * math.pi / 3) * rho * (outer**3 - r**3)
            observed = row["p_inner_pa"] - row["p_outer_pa"]
            drops.append((observed, rho * G * m_mid / mid**2 * (outer - r)))
            r = outer
        if not drops:
            raise ValueError("EMPTY_PROFILE")
        return r, m, G * m / r**2, drops
    r, m, g, drops = evaluate(fine)
    _, cm, cg, coarse_drops = evaluate(coarse)
    tol = CONFIG["radial_tolerances"]
    rel = lambda x, y: abs(x - y) / abs(y)
    metrics = dict(mass=rel(m, targets["mass_kg"]), gravity=rel(g, targets["g_m_s2"]),
                   radius=rel(r, targets["radius_m"]),
                   hydrostatic=sum(abs(a-b) for a,b in drops)/sum(abs(b) for _,b in drops),
                   refinement=max(rel(cm, m), rel(cg, g),
                                  rel(sum(b for _, b in coarse_drops), sum(b for _, b in drops))))
    criteria = dict(mass=tol["radial_mass_relative"], gravity=tol["surface_g_relative"],
                    radius=tol["surface_g_relative"], hydrostatic=tol["radial_hydrostatic_relative"],
                    refinement=tol["radial_refinement_relative"])
    metrics["surface_pressure"] = abs(fine[-1]["p_outer_pa"]-targets["surface_pressure_pa"])/max(1.,abs(targets["surface_pressure_pa"]))
    criteria["surface_pressure"] = tol["interface_pressure_relative"]
    external = ("interfaces", "elemental_balance", "redox_water", "sensitivity", "pressure_uncertainty")
    return dict(metrics=metrics, pass_diagnostics=all(metrics[k] <= v for k,v in criteria.items()),
                missing_independent_evidence=[k for k in external if independent_coverage.get(k) is not True])
