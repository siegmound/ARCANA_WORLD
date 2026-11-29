"""Physical gate diagnostics with frozen original providers."""
from local import Executor,Task
from setup import Path, save
from base import parent
from chemistry import Pool,NoBudget,atomic_masses
from scipy.optimize import linprog
import json
import sys
import numpy as np


def endmembers(payload):
    p,t=payload
    pool=Pool("SLB_2024",NoBudget())
    failures={}
    for name,mineral in pool.endmembers.items():
        mineral.set_state(p*1e9,t)
        try:
            if not np.isfinite(mineral.molar_gibbs) or mineral.molar_volume<=0:
                raise ValueError("invalid Gibbs or volume")
        except Exception as exc:
            meth=mineral.method
            eos=mineral.params
            sampled=[]
            for ratio in np.linspace(.4,1.25,171):
                v=ratio*eos["V_0"]
                try:
                    pressure=meth.pressure(t,v,eos)
                    bulk=meth.isothermal_bulk_modulus_reuss(pressure,t,v,eos)
                    if np.isfinite(pressure) and np.isfinite(bulk) and bulk>0:
                        sampled.append((float(ratio),float(pressure/1e9)))
                except Exception:
                    continue
            bracket=[list(a+b) for a,b in zip(sampled,sampled[1:])
                     if a[1]>=p>=b[1] and b[0]-a[0]<.00501]
            failures[name]={"error":str(exc),"sampled_KT_positive":len(sampled),
                            "positive_KT_sampled_pressure_range_GPa":[min(x[1] for x in sampled),max(x[1] for x in sampled)] if sampled else [],
                            "usable_sample_brackets":bracket}
    return {"P_GPa":p,"T_K":t,"failures":failures}


def inventory():
    data=json.loads((parent("P1R2_COMPLETE")/"INVENTORY_COMPARISON.json").read_text())
    benchmark=next(x["bulk"] for x in data["fixed_planet_inventory"] if x["alternative"]=="REFERENCE_METAL_CONTROL")
    elements=list(benchmark)
    matrix=[]
    formulas=[{"Mg":1,"O":1},{"Fe":1,"O":1},{"Si":1,"O":2},{"Al":2,"O":3},
              {"Ca":1,"O":1},{"Na":2,"O":1},{"Fe":1},{"Ni":1},{"Ni":1,"O":1}]
    for formula in formulas:
        weights=np.array([formula.get(e,0)*atomic_masses[e] for e in elements])
        matrix.append(weights/sum(weights))
    outputs=[]
    for include_nio in (False,True):
        A=np.array(matrix if include_nio else matrix[:-1]).T
        b=np.array(list(benchmark.values()))
        for fraction in (None,.2,.3,.4):
            core=np.array([int(i in (6,7)) for i in range(A.shape[1])])
            equality=A if fraction is None else np.vstack([A,core])
            target=b if fraction is None else np.r_[b,fraction]
            results=[]
            for sign in (1,-1):
                sol=linprog(sign*core,A_eq=equality,b_eq=target,bounds=(0,None),method="highs",options={"threads":1})
                if sol.success:
                    error=max(abs(equality@sol.x-target))
                    if error>1e-10:
                        raise ValueError("INVENTORY_BALANCE")
                    results.append({"core_fraction":float(core@sol.x),"balance":float(error),
                                    "allocation":sol.x.tolist()})
                else:
                    results.append({"status":sol.message})
            outputs.append({"NiO_stoichiometry_only":include_nio,"target_core_fraction":fraction,"bounds":results})
    return outputs


if __name__=="__main__":
    dest=Path(sys.argv[1])
    tasks=[Task(("roots",p,t),(p,t)) for p in (25,50,75,100,125,150) for t in (1800,2000,2200)]
    with Executor(endmembers,4,len(tasks)) as ex:
        roots=[value for _,value in ex.map(tasks)]
    save(dest/"root_brackets.json",roots)
    save(dest/"fixed_inventory.json",inventory())
