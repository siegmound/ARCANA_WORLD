"""Bounded K14, olivine and source-scope diagnostics."""
import json
import math
from pathlib import Path
import sys

from admission import CONTRACT, ORIGINAL, digest, load, preflight, state_digest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "r6_t0_r6"))
from r6env import Executor, Task
import komabayashi as k14
from thermal import heat_w

CFG = load(CONTRACT)
# HK03 comparison, with MPa and micrometres as in the source tables.
# Wet coefficients use water concentration in H/10^6 Si, not fugacity.
LAWS = {
    "dry_diff": (1.5e9, 1., 3., 0., 375e3, 5e-6),
    "wet_diff": (1.e6, 1., 3., 1., 335e3, 4e-6),
    "dry_disl": (1.1e5, 3.5, 0., 0., 530e3, 14e-6),
    "wet_disl": (90., 3.5, 0., 1.2, 480e3, 11e-6),
}

def olivine(stress, pressure, temperature, grain_m, water_h_per_million_si, composition):
    values = (stress, pressure, temperature, grain_m, water_h_per_million_si)
    if any(x is None or not math.isfinite(x) for x in values):
        raise ValueError("UNKNOWN_CONSTITUTIVE_INPUT")
    if (composition != "olivine_HK03_comparison" or not 0 <= pressure <= 2e9
            or not 1373 <= temperature <= 1573 or not 0 < grain_m or stress <= 0
            or not 0 <= water_h_per_million_si <= 1000):
        raise ValueError("OLIVINE_COMPARISON_DOMAIN")
    prefix = "dry" if water_h_per_million_si == 0 else "wet"
    rates = {}
    for name, (a, n, m, h, E, V) in LAWS.items():
        if not name.startswith(prefix):
            continue
        rates[name] = (a*(stress/1e6)**n*(grain_m*1e6)**(-m)
                       * water_h_per_million_si**h*math.exp(-(E+pressure*V)/(k14.R*temperature)))
    total = sum(rates.values())
    return dict(rates_s_inverse=rates, scalar_secant_Pa_s=stress/(2*total),
                dissipative_proxy_w_m3=stress*total, interpretation="scalar laboratory proxy")

def k14_point(pt):
    p, T = pt
    pressure = p*1e9
    r = {}
    for phase in ("hcp", "fcc", "Fe_liq"):
        v = k14.volume(phase, pressure, T, "cold_ratio")
        g = lambda pp, tt, n=40: k14.gibbs(phase, pp, tt, "cold_ratio", n)
        # One-sided second-order derivative at the published envelope's edge.
        h = 5e6
        dg = (3*g(pressure,T)-4*g(pressure-h,T)+g(pressure-2*h,T))/(2*h)
        cp = -T*(g(pressure,T+1)-2*g(pressure,T)+g(pressure,T-1))
        vp = (3*v-4*k14.volume(phase,pressure-h,T,"cold_ratio")
              +k14.volume(phase,pressure-2*h,T,"cold_ratio"))/(2*h)
        r[phase] = dict(g_j_mol=g(pressure,T), cp_j_mol_k=cp, volume_m3_mol=v,
                        bulk_pa=-v/vp, pressure_derivative_rel=abs(dg/v-1),
                        quadrature_g_rel=abs(g(pressure,T,24)-g(pressure,T))/max(1,abs(g(pressure,T))))
    passed = all(v["cp_j_mol_k"] > 0 and v["bulk_pa"] > 0
                 and v["pressure_derivative_rel"]<=CFG["radial_tolerances"]["thermodynamic_derivative_relative"]
                 and v["quadrature_g_rel"]<=1e-6 for v in r.values())
    return dict(p_gpa=p, t_k=T, phases=r, minimum=min(r,key=lambda x:r[x]["g_j_mol"]), passed=passed)

def output(dest):
    cfg=dict(p_pa=2e9,t_k=1573,composition_id="olivine_HK03_comparison")
    points=[(p,t) for p in CFG["k14"]["pure_demo_P_GPa"] for t in CFG["k14"]["pure_demo_T_K"]]
    with Executor(k14_point, 8, len(points), seconds=90) as executor:
        krows=[r for _,r in executor.map(Task(("k14",*pt),pt) for pt in points)]
    rows={}
    for label,p,T,grain,water in (("dry",2e9,1573,.001,0),("wet",2e9,1573,.001,1000),
                                  ("fine",2e9,1573,.0005,0),("cool",2e9,1473,.001,0),
                                  ("low_p",1e9,1573,.001,0)):
        rows[label]=olivine(50e6,p,T,grain,water,cfg["composition_id"])
    ratio=rows["fine"]["rates_s_inverse"]["dry_diff"]/rows["dry"]["rates_s_inverse"]["dry_diff"]
    radiogenic={k:dict(per_kg_initial_w=heat_w(k,1.,0),absolute_arcana_w=None)
                for k in ("U238","U235","Th232","K40")}
    status={}
    for prod in ("T0-R","T0-M","T0-C"):
        payload=dict(support_id="unbound_support",dependencies={},scope="diagnostic")
        state=dict(**payload,payload=payload,state_id=state_digest(payload),
                   contract_sha256=digest(ORIGINAL if prod=="T0-R" else CONTRACT))
        status[prod]=preflight(prod,dest.parent,state,[cfg])
    report=dict(K14_differential=krows,K14_full_path_admitted=False,olivine=rows,
                grain_exponent_pass=abs(ratio-8)<1e-10,radiogenic=radiogenic,
                G43=dict(absolute_pressure=None,geocentric_frame=None,flux_owner=None,
                         D12_EXCLUDED=None,UNKNOWN=None),
                preflight=status,radial_calls=0,physical_states_admitted=0)
    with dest.open("x") as f:
        json.dump(report,f,indent=2,allow_nan=False)
        f.write("\n")

if __name__ == "__main__":
    output(Path(sys.argv[1]))
