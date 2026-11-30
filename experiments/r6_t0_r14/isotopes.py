"""Disaggregate the six frozen element ledgers using direct T0 isotope priors."""
import argparse
import json
import math
from pathlib import Path
import sys
import warnings

import numpy as np
from scipy.optimize import OptimizeWarning, linprog

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "r6_t0_r12"), str(HERE.parent / "r6_t0_r13")]
from gravity import load, sealed
from static_audit import ALPHA, AMU, ISOTOPES, NUCLIDES, PARENTS

PIN = load(HERE/"isotope_contract.json")
M = PIN["atomic_mass_u"]
C2 = 299792458.**2
YEAR = 365.25*86400.
RATIO = PIN["atom_fraction_nominal_delta"]
TOL = PIN["tolerance"]


def solve_elements(stocks):
    """Use dimensionless isotope mass fractions within each fixed owner element."""
    groups = [(owner, elem, tuple(items)) for owner in stocks for elem, items in RATIO.items() if stocks[owner][elem] > 0]
    size = sum(len(iso) for _, _, iso in groups)
    eq, ub, limits, objective, table = [], [], [], np.zeros(size), []
    offset = 0
    for owner, elem, iso in groups:
        block = slice(offset, offset+len(iso))
        masses = np.array([M[k] for k in iso])
        mid, spread = np.array([RATIO[elem][k] for k in iso]).T
        mass_weights = masses*mid / (masses @ mid)
        objective[block] = 1./np.maximum(mass_weights,1e-5)
        norm = np.zeros(2*size)
        norm[block] = 1.
        eq.append(norm)
        for i,(center,delta) in enumerate(zip(mid,spread,strict=True)):
            for direction in (1.,-1.):
                atoms = -direction*(center+direction*delta)/masses
                atoms[i] += direction/masses[i]
                row = np.zeros(2*size)
                row[block] = atoms
                ub.append(row)
                limits.append(0.)
                cost = np.zeros(2*size)
                cost[offset+i] = direction
                cost[size+offset+i] = -1.
                ub.append(cost)
                limits.append(direction*mass_weights[i])
        table.append((owner, elem, iso, block))
        offset += len(iso)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore",category=OptimizeWarning,message="Unrecognized options")
        result = linprog(np.r_[np.zeros(size),objective], A_eq=eq, b_eq=np.ones(len(eq)), A_ub=ub, b_ub=limits,
                         bounds=(0.,None), method="highs",
                         options={"threads":1,"primal_feasibility_tolerance":1e-10,"dual_feasibility_tolerance":1e-10})
    if not result.success:
        raise ValueError(result.message)
    output = {owner:{k:0. for items in RATIO.values() for k in items} for owner in stocks}
    for owner,elem,iso,block in table:
        fractions = result.x[block]
        counts = fractions / [M[k] for k in iso]
        if not math.isclose(sum(fractions),1.,rel_tol=TOL) or abs(sum(counts/counts.sum())-1.)>TOL:
            raise ValueError("R14_ISOTOPE_SIMPLEX")
        for k,share in zip(iso,counts/counts.sum(),strict=True):
            center, delta = RATIO[elem][k]
            if abs(share-center)>delta+TOL:
                raise ValueError("R14_ISOTOPE_PRIOR")
        output[owner].update({k: float(s*stocks[owner][elem]) for k,s in zip(iso,fractions,strict=True)})
    return output, float(result.fun)


def chain(name, kg):
    """Neutral atom endpoint Q accounting, original heat-effective constants separately."""
    branches = PARENTS[name][1] if name in PARENTS else {"Pb206": (M["Pb206"],1.)}
    alpha = ALPHA[name] if name in ALPHA else {"U234":7,"Th230":6}[name]
    branch_q = {}
    number = int(name.lstrip("KThU"))
    for product,(_,weight) in branches.items():
        daughter_number = int(product.lstrip("CaArPb"))
        if number != daughter_number + 4*alpha:
            raise ValueError("R14_BARYON")
        mass_loss = math.fsum((M[name],-M[product],-alpha*M["He4"]))*AMU
        if mass_loss <= 0:
            raise ValueError("R14_Q_DOMAIN")
        branch_q[product] = dict(atom_fraction=weight, mass_defect_kg_per_decay=mass_loss, Q_total_J_per_decay=mass_loss*C2)
    atoms = kg/(AMU*M[name])
    row = dict(parent_kg=kg,parent_atoms=atoms,initial_parent_nucleons=number*atoms,
               alpha_per_chain=alpha,branch_Q=branch_q,energy_heat_W_at_T0=None,
               heat_energy_J_per_decay=None)
    if name in NUCLIDES:
        lam = math.log(2)/(ISOTOPES["isotope_half_life_years"][name]*YEAR)
        heat = NUCLIDES[name][1] * M[name]*AMU/lam
        total_q = math.fsum(r["Q_total_J_per_decay"]*r["atom_fraction"] for r in branch_q.values())
        if not 0 < heat < total_q:
            raise ValueError("R14_HEAT_FRACTION")
        row.update(energy_heat_W_at_T0=NUCLIDES[name][1]*kg, heat_energy_J_per_decay=heat,
                   branch_weighted_total_Q_J_per_decay=total_q, heat_fraction_of_Q=heat/total_q,
                   nonthermal_or_escaping_J_per_decay=total_q-heat)
    return row


def run(out, r12):
    source = load(sealed(r12,"ensemble_retry/ensemble.json",PIN["R12_manifest"]))
    cert = load(sealed(r12,"gravity_certificate.json",PIN["R12_manifest"]))
    mass = cert["derived_mass_total_kg"]
    assert len(source["rows"]) == PIN["max_optimizations"] and cert["verdict"] == "PASS"
    reports = []
    for row in source["rows"]:
        r = row["result"]
        if not r["feasible"]:
            raise ValueError("R14_SOURCE_INFEASIBLE")
        stocks = r["allocation_kg_per_kg"]
        fit, residual = solve_elements(stocks)
        owners = {}
        for owner, elements in stocks.items():
            if not math.isclose(math.fsum(elements.values()),r["reservoir_mass_kg_kg"][owner],rel_tol=TOL):
                raise ValueError("R14_RESERVOIR_CLOSURE")
            for e, items in RATIO.items():
                if not math.isclose(math.fsum(fit[owner][k] for k in items),elements[e],rel_tol=TOL):
                    raise ValueError("R14_MASS_CLOSURE")
            original = r["radiogenic_isotopes_by_owner"][owner]
            excess = {e: max(0.,sum(x["initial_parent_mass_kg"] for k,x in original.items() if k.rstrip("0123456789")==e)
                                  - elements[e]*mass) for e in RATIO}
            parents = {k:chain(k,v*mass) for k,v in fit[owner].items() if k not in {"K39","K41"}}
            bounds = {k: [0.,elements[k.rstrip("0123456789")]*mass] if k.rstrip("0123456789") in elements else None
                      for k in ("Ca40","Ar40","Pb206","Pb207","Pb208","He4")}
            owners[owner] = dict(T0_element_kg={k:v*mass for k,v in elements.items()},subdivision_kg={k:v*mass for k,v in fit[owner].items()},
                                 R13_excess_preserved_kg=excess,parent_diagnostics=parents,
                                 native_T0_daughters={k:dict(stock_kg=None,interval_kg=v) for k,v in bounds.items()})
        if not math.isclose(math.fsum(r["reservoir_mass_kg_kg"].values()),1.,rel_tol=TOL):
            raise ValueError("R14_GLOBAL_MASS")
        reports.append(dict(case=[row["family"],row["variant"]],owners=owners,owner_mass_kg={
            k:v*mass for k,v in r["reservoir_mass_kg_kg"].items()}, objective=residual,
            T0_joint_element_and_parent_balance="PASS_CANDIDATE", speciation_scope=r["redox_scope"],
            isotopic_speciation="UNKNOWN", geography=r["conditioned_against_R11"]))
    report=dict(candidates=reports, total_mass_kg=mass, future_inverse_status=PIN["later_epoch_inversion"],
                chain_scope="Q for neutral ground-state endpoints; short-lived intermediates and owner transport are unbound. Heat-effective U238 rate includes its chain in the R13 convention; no separate U234 or Th230 heat added.",
                physical_elapsed_seconds=0, admitted=False)
    with out.open("x") as f:
        json.dump(report,f,indent=2,allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    run(*(Path(x) for x in sys.argv[1:]))
