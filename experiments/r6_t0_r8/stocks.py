"""Linear reservoir feasibility on an independently sourced bulk element table."""
from pathlib import Path
import json
import sys

import numpy as np
from scipy.optimize import linprog

PIN=json.loads(Path(__file__).with_name("element_sources.json").read_text())
R=("core","mantle","crust","hydrosphere","atmosphere")
ATOMS={"Mg":24.305,"Si":28.0855,"Al":26.9815385,"Ca":40.078,"Na":22.989769,
       "Fe":55.845,"K":39.0983,"Ti":47.867,"P":30.973762,"Cr":51.9961,
       "Mn":54.938044,"O":15.9994,"H":1.00794}
OXIDE_O={"Mg":1,"Si":2,"Al":1.5,"Ca":1,"Na":.5,"Fe":1,
         "K":.5,"Ti":2,"P":2.5,"Cr":1.5,"Mn":1}
VOLATILES={"H","C","N","S","Cl","Br","F","I"}
EOS_ELEMENTS={"O","Mg","Si","Al","Ca","Na","Fe","Ni","H","C","N","S"}

def raw_scenario(scale):
    a,b=scale
    return {e:v*1e-6*(b if e in VOLATILES else a if e in {"Mg","Si","Ca","Al","Ti"} else 1.)
            for e,v in PIN["ppm"].items()}

def scenario(scale):
    a=raw_scenario(scale)
    reserved=PIN["atmosphere"]["share"]*PIN["atmosphere"]["N_O_Ar_mass_fractions_for_benchmark"][2]
    source=a["Fe"]
    a["Fe"]=1-reserved-sum(v for e,v in a.items() if e!="Fe")
    if abs(a["Fe"]/source-1)>0.01:
        raise ValueError("SOURCE_FE_MASS_ENVELOPE")
    return a

def solve(bulk,ferric,goal=None,forbid_core_si=False):
    elements=list(bulk)
    ix={(r,e):i for i,(r,e) in enumerate((r,e) for r in R for e in elements)}
    n=len(ix)+1
    # Last variable is H2O mass, scaled to 10^-4 kg/kg.
    water=n-1
    eq,eb,ub,bb=[],[],[],[]
    bounds=[(0,1)]*(n-1)+[tuple(x/1e-4 for x in PIN["hydrosphere"]["water_mass_fraction_range"])]
    def stock(r,e):
        a=np.zeros(n); a[ix[r,e]]=bulk[e]; return a
    def normal(a,b,array,right):
        factor=max(np.max(np.abs(a)),abs(b),1e-20)
        array.append(a/factor); right.append(b/factor)
    def E(a,b): normal(a,b,eq,eb)
    def U(a,b): normal(a,b,ub,bb)
    for e in elements:
        E(sum((stock(r,e) for r in R)),bulk[e])
        if e not in ("O","H"):
            bounds[ix["hydrosphere",e]]=(0,0)
        if e not in ("N","O"):
            bounds[ix["atmosphere",e]]=(0,0)
    for e,f in PIN["partition_bounds_stock_fraction"].items():
        bounds[ix["core",e]]=tuple(f)
    if forbid_core_si: bounds[ix["core","Si"]]=(0,0)
    for e,count in (("O",1),("H",2)):
        a=stock("hydrosphere",e)
        a[water]=-1e-4*ATOMS[e]*count/(ATOMS["O"]+2*ATOMS["H"])
        E(a,0.)
    # Remaining atmosphere Ar is explicitly outside the independently tabulated bulk.
    for e,y in zip(("N","O"),PIN["atmosphere"]["N_O_Ar_mass_fractions_for_benchmark"][:2],strict=True):
        E(stock("atmosphere",e),y*PIN["atmosphere"]["share"])
    total={r:sum(stock(r,e) for e in elements) for r in R}
    for r,key in (("core","core_mass_bounds"),("crust",None)):
        lo,hi=PIN[key] if key else PIN["crust"]["mass_bounds"]
        U(total[r],hi);U(-total[r],-lo)
    for e,(lo,hi) in PIN["crust"]["major_mass_fractions"].items():
        U(stock("crust",e)-hi*total["crust"],0.)
        U(lo*total["crust"]-stock("crust",e),0.)
    for r in ("mantle","crust"):
        demand=sum(stock(r,e)*ATOMS["O"]*(nu+(.5*ferric if e=="Fe" else 0.))/ATOMS[e]
                   for e,nu in OXIDE_O.items())
        # Allow excess O only as an explicit unassigned budget, never as a new element source.
        U(demand-stock(r,"O"),0.)
    obj=np.zeros(n) if goal is None else goal[0]*stock(goal[1],goal[2])/bulk[goal[2]]
    fit=linprog(obj,A_eq=eq,b_eq=eb,A_ub=ub,b_ub=bb,bounds=bounds,
                method="highs",options={"primal_feasibility_tolerance":1e-9,"dual_feasibility_tolerance":1e-9})
    if not fit.success:
        return dict(feasible=False,solver_status=int(fit.status),message=fit.message)
    allocation={r:{e:float(fit.x[ix[r,e]]*bulk[e]) for e in elements} for r in R}
    residual=max(abs(sum(allocation[r][e] for r in R)/bulk[e]-1.) for e in elements)
    if residual>1e-10:
        raise ValueError("ELEMENT_BALANCE")
    if np.max(np.asarray(ub)@fit.x-bb)>1e-9:
        raise ValueError("INEQUALITY_BALANCE")
    oxygen={}
    for r in ("mantle","crust"):
        oxygen[r]=allocation[r]["O"]-sum(allocation[r][e]*ATOMS["O"]*(nu+(.5*ferric if e=="Fe" else 0.))/ATOMS[e]
                      for e,nu in OXIDE_O.items())
    isotopes={r:{k:allocation[r][e]*fraction for k,(e,fraction) in PIN["isotope_shares"].items()} for r in R}
    return dict(feasible=True,max_element_relative=residual,allocation_kg_per_kg=allocation,
                conditional_isotope_kg_per_kg=isotopes,oxygen_after_modelled_oxides_kg_per_kg=oxygen,
                tracked_mass_kg_per_kg={r:sum(row.values()) for r,row in allocation.items()},
                objective_value=float(fit.fun),water_kg_per_kg=float(fit.x[water]*1e-4))

def report(path):
    reserved=PIN["atmosphere"]["share"]*PIN["atmosphere"]["N_O_Ar_mass_fractions_for_benchmark"][2]
    result={}
    for name,scale in PIN["source_uncertainty_scenarios"].items():
        raw=raw_scenario(scale)
        try:
            bulk=scenario(scale)
        except ValueError as error:
            result[name]=dict(source_gate=str(error),raw_source_rounding_residual=1-sum(raw.values()),
                              ferric={str(z):dict(feasible=False,reason=str(error))
                                      for z in PIN["redox_ferric_fraction"]})
            continue
        residual=1-reserved-sum(bulk.values())
        if abs(residual)>1e-10:
            raise ValueError("SOURCE_TOTAL_MASS")
        result[name]={"bulk_kg_per_kg":bulk,"raw_source_rounding_residual":1-sum(raw.values()),
                      "normalized_total_mass_residual":residual,
                      "Fe_mass_closure_delta":bulk["Fe"]-raw["Fe"],
                      "ferric":{str(z):solve(bulk,z) for z in PIN["redox_ferric_fraction"]}}
    base=scenario([1,1])
    ranges={}
    for r,e in (("core","Si"),("core","O"),("crust","Cu"),("crust","U"),("mantle","H")):
        vals=[solve(base,.04,(s,r,e)) for s in (1.,-1.)]
        ranges[f"{r}/{e}"]=[v["allocation_kg_per_kg"][r][e] if v["feasible"] else None for v in vals]
    negative=solve(base,.04,forbid_core_si=True)
    data=dict(source=PIN["bulk_table"],scope=PIN["scope"],scenarios=result,
              nominal_ferric_004_marginals=ranges,negative_zero_core_si=negative,
              EOS_inputs=sorted(EOS_ELEMENTS),tracers=sorted(set(base)-EOS_ELEMENTS),
              reserved_Ar_in_atmosphere_kg_kg=reserved,
              unresolved=["non-atmospheric Ar and unreported components",
                          "trace and volatile phase speciation","ocean salinity and dissolved stocks",
                          "ARCANA spatial and stock authority","crust oceanic and soils"],
              qualified_planet=False)
    with path.open("x") as f:
        json.dump(data,f,indent=2,allow_nan=False);f.write("\n")

if __name__=="__main__":
    report(Path(sys.argv[1]))
