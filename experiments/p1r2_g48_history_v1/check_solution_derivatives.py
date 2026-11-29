"""Finite differences of the native solution Gibbs at fixed composition."""
from common import Budget, CON, ROOTS, bounded, write
bounded()
import numpy as np
from thermo_provider import Pool

budget = Budget("A", CON["A"]["budgets"])
rows = []
P,T,dp,dt = 25e9,2000.,1e6,.1
for version in ["SLB_2011","SLB_2024"]:
    pool = Pool(version,budget)
    for group in pool.groups:
        phase = group["phase"]
        if not hasattr(phase,"solution_model"):
            continue
        n = np.ones(len(group["allowed"]))
        x = n/sum(n)
        def evaluate(p,t):
            budget.reserve("qualification_states")
            phase.set_state(p,t)
            return pool.phase_values(group,x,True)
        row={"version":version,"phase":group["name"],"P_Pa":P,"T_K":T}
        try:
            center = evaluate(P,T)
            plus,minus = evaluate(P+dp,T),evaluate(P-dp,T)
            hot,cold = evaluate(P,T+dt),evaluate(P,T-dt)
            volume = center["molar_volume"]
            predicted = [(plus["molar_gibbs"]-minus["molar_gibbs"])/(2*dp),
                         -(hot["molar_gibbs"]-cold["molar_gibbs"])/(2*dt),
                         T*(hot["molar_entropy"]-cold["molar_entropy"])/(2*dt),
                         -(plus["molar_volume"]-minus["molar_volume"])/(2*dp)/volume]
            direct = [volume,center["molar_entropy"],center["molar_heat_capacity_p"],
                      1/center["isothermal_bulk_modulus_reuss"]]
            names = ["V","S","Cp","compressibility"]
            errors = {k:abs(a/b-1) for k,a,b in zip(names,predicted,direct)}
            row.update(errors=errors,pass_gate=min(direct)>0 and max(errors.values())<=1e-4)
            if len(x)>1:
                phase.set_state(P,T)
                eps = 1e-5
                direction = np.eye(len(x))[0]-np.eye(len(x))[-1]
                g0 = pool.phase_values(group,x)[1]
                gplus = pool.phase_values(group,x+eps*direction)[0]
                gminus = pool.phase_values(group,x-eps*direction)[0]
                error = abs((gplus-gminus)/(2*eps)-g0@direction)/max(abs(g0@direction),1.)
                row["mixing_derivative_relative"] = error
                row["pass_gate"] = bool(row["pass_gate"] and error<=1e-4)
        except Exception as exc:
            row.update(error=repr(exc),pass_gate=False)
        rows.append(row)
write(ROOTS["A"]/"SOLUTION_DERIVATIVES.json",{"checks":rows,
      "passed":sum(r["pass_gate"] for r in rows),"full_phase_transitions_qualified":False})
