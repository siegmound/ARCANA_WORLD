"""Local constitutive diagnostics and element inventories, without radial integration."""
from common import Budget, CON, OLD, ROOTS, bounded, write

bounded()
import json
import numpy as np
from scipy.optimize import brentq
from thermo_provider import Pool

root = ROOTS["A"]
budget = Budget("A", CON["A"]["budgets"])
source = json.loads((OLD / "COMPOSITION_ALTERNATIVES.json").read_text())
scenarios = source["candidate_stock_scenarios"]
fixed = []
for row in scenarios:
    if row["core_mass_fraction_PRIOR"] != .3:
        continue
    mantle = row["mantle_element_mass_fractions"]
    core = row["core_element_mass_fractions"]
    bulk = row["planet_element_mass_fractions"]
    for cmf in [.2, .3, .4]:
        # Keep alloy proportions fixed, recompute the residual inventory.
        residue = {e: (v-cmf*core.get(e, 0.))/(1-cmf) for e,v in bulk.items()}
        feasible = min(residue.values()) >= -1e-15
        error = max(abs((1-cmf)*residue[e]+cmf*core.get(e,0.)-bulk[e]) for e in bulk)
        assert error <= 1e-10
        fixed.append({"alternative":row["alternative"],"core_fraction":cmf,
                      "bulk":bulk,"residual_mantle":residue,"nonnegative":feasible,
                      "six_oxide_provider_compatible": False,
                      "element_balance_error":error,
                      "scope":"element bookkeeping only; oxygen speciation and partition equilibrium unresolved"})
write(root/"INVENTORY_COMPARISON.json",{"varying_planet_inventory":scenarios,
                                      "fixed_planet_inventory":fixed})
pool = Pool("SLB_2024",budget)
seed = json.loads((root/"equilibrium_conditioned02/SLB_2024.json").read_text())
n = np.array(seed["n"])

def state(p,t):
    budget.reserve("qualification_states")
    pool.set_state(p,t)
    mass = pool.masses @ n
    values = {"S":0., "Cp":0., "V":0., "alphaV":0., "H":0.}
    for group in pool.groups:
        amounts = n[group["slice"]]
        total = sum(amounts)
        if total <= 1e-10:
            continue
        props = pool.phase_values(group, amounts, True)
        for key, prop in [("S","molar_entropy"),("Cp","molar_heat_capacity_p"),
                          ("V","molar_volume"),("H","molar_enthalpy")]:
            values[key] += total*props[prop]
        values["alphaV"] += total*props["molar_volume"]*props["thermal_expansivity"]
    return {"S_J_kg_K":values["S"]/mass,"Cp_J_kg_K":values["Cp"]/mass,
            "rho_kg_m3":mass/values["V"],"h_J_kg":values["H"]/mass,
            "alpha_K_inv":values["alphaV"]/values["V"]}

rows = []
try:
    reference = state(25e9,2000.)
    for p in [25e9,26e9,27e9]:
        t = brentq(lambda t:state(p,t)["S_J_kg_K"]-reference["S_J_kg_K"],
                   1900.,2200.,xtol=1e-8)
        props = state(p,t)
        delta = 100.*np.exp((p-27e9)/1e9)
        boundary = state(p,t+delta)
        rows.append({"P_Pa":p,"isentropic_T_K":t,**props,
                     "S_residual_relative":abs(props["S_J_kg_K"]/reference["S_J_kg_K"]-1),
                     "boundary_trial_T_K":t+delta,"boundary_trial":boundary})
    status = "FROZEN_ASSEMBLAGE_DIAGNOSTIC"
except Exception as exc:
    status = repr(exc)
write(root/"THERMAL_DIAGNOSTIC.json",{"status":status,"states":rows,
      "chemical_gate":seed["status"],"equilibrium_adiabat_qualified":False,
      "radial_integrations":0,"P2_selected":False})
