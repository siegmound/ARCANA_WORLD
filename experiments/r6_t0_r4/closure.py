"""Phase-order checks, fixed-stock accounting and a closed thermal fixture."""
from context import CON,Path,save
from iron import PHASES
from base import parent,sha
import json
import sys
from scipy.optimize import brentq
import numpy as np


def phase_order():
    output=[]
    for pressure in (125,328.9):
        p=pressure*1e9
        temperatures=range(3500,6001,25)
        nodes={t:{k:v.state(p,t)["G"] for k,v in PHASES.items()} for t in temperatures}
        minima=[{"T":t,"minimum":min(row,key=row.get)} for t,row in nodes.items()]
        crossings=[]
        for a,b in (("hcp","liq"),("fcc","liq"),("fcc","hcp")):
            for lo,hi in zip(temperatures,list(temperatures)[1:]):
                if (nodes[lo][a]-nodes[lo][b])*(nodes[hi][a]-nodes[hi][b])>=0:
                    continue
                t=brentq(lambda t:PHASES[a].state(p,t)["G"]-PHASES[b].state(p,t)["G"],lo,hi)
                energy={k:v.state(p,t)["G"] for k,v in PHASES.items()}
                margin=energy[a]-min(energy.values())
                crossings.append(dict(pair=[a,b],T=t,status="COMMON_MINIMUM" if margin<=1e-5
                                      else "METASTABLE_PAIRWISE",above_minimum_J_mol=margin,
                                      Gibbs_relative_to_hcp={k:v-energy["hcp"] for k,v in energy.items()}))
        output.append(dict(P_GPa=pressure,tested_minima=minima,crossings=crossings,
                           endpoint_differences_J_mol={t:{k:v-nodes[t]["hcp"] for k,v in nodes[t].items()}
                                                        for t in (3500,6000)}))
    return output


def inventory_gate():
    root=parent("P1R2_COMPLETE")
    source="INVENTORY_COMPARISON.json"
    data=json.loads((root/source).read_text())
    want=json.loads((root/"MANIFEST.json").read_text())["files"][source]
    if sha(root/source)!=want:
        raise ValueError("INVENTORY_SOURCE_HASH")
    rows=[]
    for r in data["fixed_planet_inventory"]:
        if r["element_balance_error"]>1e-10:
            raise ValueError("SOURCE_ELEMENT_BALANCE")
        rows.append(dict(alternative=r["alternative"],metal_mass_fraction=r["core_fraction"],
                         fixed_bulk=r["bulk"],residual_mantle=r["residual_mantle"],
                         algebraic_nonnegative=r["nonnegative"],balance=r["element_balance_error"],
                         conditional_six_oxide_compatibility=r["six_oxide_provider_compatible"]))
    return dict(data_sha=want,fixed_stock_cases=rows,energy_stationarity_evaluated=False,
                missing=["simultaneous solid/liquid Fe-Ni endmember G in common phase gauge",
                         "Ni in oxide solution and O/light-element partition in metal",
                         "P-T support and chemical potentials of both reservoirs and interface"],
                physical_partition_qualified=False,radial_admitted=False)


def thermal_fixture(T_left,T_right,edge_resistances,powers):
    """Stationary heat exchange. Resistances in K/W; supplied powers in W."""
    a,b,c=edge_resistances
    hl,hr=powers
    if min(a,b,c)<=0:
        raise ValueError("NONPOSITIVE_RESISTANCE")
    M=np.array([[1/a+1/b,-1/b],[-1/b,1/b+1/c]])
    tl,tr=np.linalg.solve(M,[hl+T_left/a,hr+T_right/c])
    ql,qi,qr=(T_left-tl)/a,(tl-tr)/b,(tr-T_right)/c
    return {"temperature_K":[tl,tr],"outward_W":[-ql,qr],"interface_W":qi,
            "power_residuals_W":[hl+ql-qi,hr+qi-qr,hl+hr+ql-qr],
            "canonical":False}


def run(dest):
    save(dest/"iron_phase_order.json",phase_order())
    save(dest/"fixed_inventory_gate.json",inventory_gate())
    thermal=thermal_fixture(2400,2000,[.4,.2,.4],[31,17])
    if max(abs(x) for x in thermal["power_residuals_W"])/48>1e-10:
        raise ValueError("HEAT_BUDGET")
    save(dest/"thermal_fixture.json",thermal)


if __name__=="__main__":
    run(Path(sys.argv[1]))
