"""Compare frozen and independently equilibrated SLB2011 solids on the R13 stencil."""
import json
import math
from pathlib import Path
import sys
import warnings

import numpy as np
from scipy.optimize import OptimizeWarning

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r12"))
from physics import EOS_MANTLE, Executor, Task, map_inventory
from gravity import sealed

sys.path.insert(0, str(HERE.parent / "r6_r3"))
from chemistry import NoBudget, Pool, solve
from burnman.utils.chemistry import atomic_masses

PIN = json.loads((HERE / "contract.json").read_text())
P0, T0 = 40.0, 1885.0
P_RANGE = PIN["reduced"]["pressure_range_GPa"]
T_RANGE = PIN["reduced"]["temperature_range_K"]
STENCIL = ((P0, T0), (P_RANGE[0], T0), (P_RANGE[1], T0),
           (P0, T_RANGE[0]), (P0, T_RANGE[1]))


def make_pool(stock):
    pool = Pool("SLB_2011", NoBudget())
    mol = np.array([stock[e] / atomic_masses[e] for e in EOS_MANTLE])
    pool.b = mol / mol[2]
    pool.As = pool.A / pool.b[:, None]
    pool.bulkO = pool.b @ list(EOS_MANTLE.values())
    pool.bulk_mass = sum(pool.b[i] * atomic_masses[e] for i, e in enumerate(EOS_MANTLE))
    pool.bulk_mass += pool.bulkO * atomic_masses["O"]
    return pool


def properties(pool, phases):
    groups = {g["name"]: g for g in pool.groups}
    total = dict(G=0., H=0., S=0., V=0., Cp_fixed=0., dVdT_fixed=0., minus_dVdP_fixed=0.)
    amounts = np.zeros(len(pool.channels))
    for phase in phases:
        group = groups[phase["name"]]
        n = np.zeros(len(group["allowed"]))
        n[phase["endmember_indices"]] = phase["amounts"]
        amounts[group["slice"]] += n
        v = pool.phase_values(group, n, properties=True)
        m = n.sum()
        for short, name in (("G", "molar_gibbs"), ("H", "molar_enthalpy"),
                            ("S", "molar_entropy"), ("V", "molar_volume"),
                            ("Cp_fixed", "molar_heat_capacity_p")):
            total[short] += m * v[name]
        total["dVdT_fixed"] += m * v["molar_volume"] * v["thermal_expansivity"]
        total["minus_dVdP_fixed"] += m * v["molar_volume"] / v["isothermal_bulk_modulus_reuss"]
    balance = max(np.max(abs(pool.As @ amounts - 1)), abs(pool.oxygen @ amounts / pool.bulkO - 1))
    identity = abs(total["H"] - total["G"] - pool.T * total["S"]) / max(abs(total["H"]), abs(total["G"]), 1.)
    if max(balance, identity) > 1e-10 or min(total["V"], total["Cp_fixed"], total["minus_dVdP_fixed"]) <= 0:
        raise ValueError("REDUCED_PROPERTY_BALANCE")
    mass = pool.bulk_mass
    return dict(G_J_kg=total["G"]/mass, H_J_kg=total["H"]/mass, S_J_kg_K=total["S"]/mass,
                V_m3_kg=total["V"]/mass, density_kg_m3=mass/total["V"], Cp_fixed_J_kg_K=total["Cp_fixed"]/mass,
                alpha_fixed_K_inv=total["dVdT_fixed"]/total["V"],
                KT_fixed_Pa=total["V"]/total["minus_dVdP_fixed"]), amounts.tolist()


def compare(payload):
    warnings.filterwarnings("ignore", category=OptimizeWarning)
    stock = payload
    pool = make_pool(stock)
    center = solve(pool, P0 * 1e9, T0, 11)
    rows = []
    for pressure, temperature in STENCIL:
        row = dict(P_GPa=pressure, T_K=temperature)
        try:
            equilibrium = solve(pool, pressure * 1e9, temperature, 29)
            row["reequilibrium"] = equilibrium
            if center["pass_local"] and equilibrium["pass_local"]:
                fixed, nf = properties(pool, center["phases"])
                free, ne = properties(pool, equilibrium["phases"])
                gap = {name: float(fixed[name] - value) for name, value in free.items()}
                row.update(frozen=fixed, equilibrated=free, frozen_minus_equilibrated=gap,
                           absolute_relative={k: abs(v / free[k]) if free[k] else None for k, v in gap.items()},
                           composition_L1=sum(abs(a - b) for a, b in zip(nf, ne, strict=True)),
                           frozen_G_above_equilibrium_within_numerics=bool(gap["G_J_kg"] >= -1e-8 * abs(free["G_J_kg"])))
        except (ValueError, RuntimeError, AssertionError) as exc:
            row["error"] = repr(exc)
        rows.append(row)
    differential = {}
    if all("frozen" in x for x in rows):
        for key in ("frozen", "equilibrated"):
            c, pm, pp, tm, tp = [x[key] for x in rows]
            dp = (P_RANGE[1]-P_RANGE[0])*1e9
            dt = T_RANGE[1]-T_RANGE[0]
            dvdp = (pp["V_m3_kg"]-pm["V_m3_kg"])/dp
            differential[key] = dict(Cp_J_kg_K=(tp["H_J_kg"]-tm["H_J_kg"])/dt,
                                     alpha_K_inv=(tp["V_m3_kg"]-tm["V_m3_kg"])/dt/c["V_m3_kg"],
                                     KT_Pa=-c["V_m3_kg"]/dvdp if dvdp < 0 else None)
    gaps = {k: differential["frozen"][k] - v if v is not None and differential["frozen"][k] is not None else None
            for k, v in differential.get("equilibrated", {}).items()}
    return dict(center=center, stencil=rows, finite_difference=differential, differential_frozen_minus_equilibrated=gaps,
                qualified=bool(differential) and all(x["frozen_G_above_equilibrium_within_numerics"] for x in rows))


def run(out, r12):
    dossier = json.loads(sealed(r12, "ensemble_retry/ensemble.json", PIN["R12_manifest"]).read_text())
    rows = dossier["rows"]
    names = [(x["family"], x["variant"]) for x in rows]
    if len(set(names)) != 6 or not all(x["result"]["feasible"] for x in rows):
        raise ValueError("R12_CANDIDATES")
    maps = [map_inventory(x["result"]) for x in rows]
    if len(STENCIL) != PIN["reduced"]["max_frozen_evaluations"] or not all(m["exact_inventory_reconstruction"] for m in maps):
        raise ValueError("SLB_MAPPING_OR_STENCIL")
    tasks = [Task(name, m["mantle_EOS_kg_kg"]) for name, m in zip(names, maps, strict=True)]
    with Executor(compare, 4, len(tasks), seconds=240) as ex:
        qualified = list(ex.map(tasks))
    result = dict(candidates=[dict(case=name, worker_task_sha256=key, inventory=m, **v)
                                   for name, (key, v), m in zip(names, qualified, maps, strict=True)],
                  full_system_phase_and_melt_error="UNBOUNDED", omission_property_error="UNBOUNDED",
                  full_system_comparator=None, stock_allocations=0, local_stencil_only=True)
    with out.open("x") as f:
        json.dump(result, f, indent=2, allow_nan=False, default=lambda x: x.item())
        f.write("\n")


if __name__ == "__main__":
    run(*(Path(x) for x in sys.argv[1:]))
