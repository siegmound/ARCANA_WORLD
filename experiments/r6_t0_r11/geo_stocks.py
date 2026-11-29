"""Geography-first LP with explicit conserved reservoirs and diagnostic slack."""
import itertools
import json
import math
from pathlib import Path
import sys
import shutil

import numpy as np
from scipy.optimize import linprog

from geography import PIN, R10, digest, load, sealed
from dossier import Coordinator, Executor, prepare, state_digest, decay
from speciation import isotope_age

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r8"))
from stocks import ATOMS, OXIDE_O, PIN as R8

SALT = load(HERE/"seawater.json")
ROCKS=("oceanic_crust","continental_crust","transitional_reserve","unknown_reserve")
OWNERS=("core","mantle",*ROCKS,"ocean","atmosphere")
SETTINGS={"primal_feasibility_tolerance": PIN["LP"]["row_feasibility"],
          "dual_feasibility_tolerance": PIN["LP"]["row_feasibility"],"threads":1}


def solutes():
    atoms = ATOMS | SALT["masses"]
    species = SALT["rows"]
    if sum(row[2] for row in species)!=0 or abs(math.fsum(row[1] for row in species)-1)>1e-12:
        raise ValueError("SALT_CHARGE_OR_MASS")
    weights = {}
    for _,fraction,_,composition in species:
        mass = sum(atoms[e]*count for e,count in composition.items())
        for e,count in composition.items():
            weights[e] = weights.get(e,0.) + fraction*atoms[e]*count/mass
    return weights


def lp(bulk,ferric,targets,salinity,objective=None,strict_water_prior=False,optimizer=None):
    elems=tuple(bulk)
    ix={(r,e):i for i,(r,e) in enumerate(itertools.product(OWNERS,elems))}
    n=len(ix)
    bounds=[(0.,1.)]*n
    constraints={"eq":[],"ub":[]}
    def evec(r,e):
        v=np.zeros(n)
        v[ix[r,e]]=bulk[e]
        return v
    def insert(label,v,b,form="eq"):
        scale=max(np.max(np.abs(v)),abs(b),1e-20)
        constraints[form].append((label,v/scale,b/scale,scale))
    total={r:sum(evec(r,e) for e in elems) for r in OWNERS}
    composition=solutes()
    ocean=targets["ocean"]
    unsalted = ocean*(1-salinity)
    water=sum(ATOMS[e]*nu for e,nu in (("H",2),("O",1)))
    demand={e:ocean*salinity*composition.get(e,0.) for e in elems}
    for e,nu in (("H",2),("O",1)):
        demand[e]+=unsalted*ATOMS[e]*nu/water
    at=R8["atmosphere"]
    fixed_air=dict(zip(("N","O"),(at["share"]*f for f in at["N_O_Ar_mass_fractions_for_benchmark"][:2]),strict=True))
    for e in elems:
        insert("element:"+e,sum(evec(r,e) for r in OWNERS),bulk[e])
        insert("ocean:"+e,evec("ocean",e),demand[e])
        insert("air:"+e,evec("atmosphere",e),fixed_air.get(e,0.))
    for e,limits in R8["partition_bounds_stock_fraction"].items():
        bounds[ix["core",e]]=tuple(limits)
    for rock in ROCKS:
        insert("geographic_mass:"+rock,total[rock],targets[rock])
    for r,limits in (("core",R8["core_mass_bounds"]),("crust",R8["crust"]["mass_bounds"])):
        vec=total[r] if r=="core" else sum(total[v] for v in ROCKS)
        lo,hi=limits
        insert(r+"_floor",-vec,-lo,"ub")
        insert(r+"_ceiling",vec,hi,"ub")
    analogues={"continental_crust":R8["crust"]["major_mass_fractions"],"oceanic_crust":{}}
    for e,limits in PIN["geo"]["ocean_oxide_wt_percent"].items():
        oxygen_count={"Si":2,"Fe":1,"Mg":1,"Ca":1}[e]
        ratio=ATOMS[e]/(ATOMS[e]+oxygen_count*ATOMS["O"])
        analogues["oceanic_crust"][e]=[v*ratio/100 for v in limits]
    oxides={}
    for r in ("mantle","oceanic_crust","continental_crust"):
        oxides[r]=sum(evec(r,e)*ATOMS["O"]*(nu+(.5*ferric if e=="Fe" else 0.))/ATOMS[e]
                      for e,nu in OXIDE_O.items())
        insert("oxidation_budget:"+r,oxides[r]-evec(r,"O"),0.,"ub")
    for r,limits in analogues.items():
        for e,(lo,hi) in limits.items():
            insert(r+":"+e+":major_floor",-evec(r,e)+lo*total[r],0.,"ub")
            insert(r+":"+e+":major_ceiling",evec(r,e)-hi*total[r],0.,"ub")
    eq,ub=constraints["eq"],constraints["ub"]
    E,EB=np.stack([v[1] for v in eq]),np.array([v[2] for v in eq])
    U,UB=np.stack([v[1] for v in ub]),np.array([v[2] for v in ub])
    cost=np.zeros(n)
    if objective:
        sign,owner,element=objective
        cost=sign*(total[owner] if element is None else evec(owner,element))
        cost=cost/max(abs(cost))
    if strict_water_prior:
        U=np.vstack((U,total["ocean"]*(1-salinity)/unsalted))
        UB=np.r_[UB,R8["hydrosphere"]["water_mass_fraction_range"][1]/unsalted]
    if optimizer is None:
        fit=linprog(cost,A_eq=E,b_eq=EB,A_ub=U,b_ub=UB,bounds=bounds,method="highs",options=SETTINGS)
    else:
        fit=optimizer(E,EB,U,UB,bounds,evec,total)
    result=dict(LP_status=int(fit.status),feasible=bool(fit.success),water_kg_kg=unsalted,solutes_kg_kg=ocean*salinity,
                salt_elements_kg_kg={e:f*ocean*salinity for e,f in composition.items()},
                target_mass_kg_kg=targets)
    if not fit.success:
        # Independent analytical infeasibility bounds; no fabricated proof from a
        # solver message. The monotone R8 water prior is checked outside the LP.
        result["analytical_element_stock_deficits_kg_kg"]={
            e:val+fixed_air.get(e,0.)-bulk[e] for e,val in demand.items() if val+fixed_air.get(e,0.)>bulk[e]}
        result["analytical_core_partition_and_surface_stock_deficits_kg_kg"]={
            e:val+fixed_air.get(e,0.)+(bulk[e]*R8["partition_bounds_stock_fraction"][e][0])-bulk[e]
            for e,val in demand.items() if e in R8["partition_bounds_stock_fraction"]
            and val+fixed_air.get(e,0.)+bulk[e]*R8["partition_bounds_stock_fraction"][e][0]>bulk[e]}
        if strict_water_prior:
            top=R8["hydrosphere"]["water_mass_fraction_range"][1]
            result["certificate_water_lower_kg_kg"]=unsalted
            result["certificate_water_upper_kg_kg"]=top
            result["certificate_gap_kg_kg"]=unsalted-top
        result["diagnostic"]=str(fit.message)
        return result
    allocation={r:{e:float(fit.x[ix[r,e]]*bulk[e]) for e in elems} for r in OWNERS}
    error=max(abs(math.fsum(row[e] for row in allocation.values())/bulk[e]-1.) for e in elems)
    masserr=max(abs(math.fsum(allocation[r].values())/v-1.) for r,v in targets.items())
    oxide_slack={r:float((evec(r,"O")-v)@fit.x) for r,v in oxides.items()}
    reserved=at["share"]*at["N_O_Ar_mass_fractions_for_benchmark"][2]
    allowance=PIN["LP"]["element_balance"]
    if (error>allowance or masserr>allowance or np.max(U@fit.x-UB)>PIN["LP"]["row_feasibility"]
            or max(abs(E@fit.x-EB))>PIN["LP"]["row_feasibility"]):
        raise ValueError("POSTFLIGHT_BALANCE")
    allocation["atmosphere"]["Ar"]=reserved
    masses={r:math.fsum(row.values()) for r,row in allocation.items()}
    if abs(math.fsum(masses.values())-1.)>allowance:
        raise ValueError("ARGON_AND_TOTAL_MASS")
    result.update(allocation_kg_per_kg=allocation,reservoir_mass_kg_kg=masses,
                  oxygen_residual_after_oxides_kg_kg=oxide_slack,element_max_relative=error,
                  geographic_mass_max_relative=masserr,ferric_fraction=ferric,
                  isotope_kg_kg={r:{k:row[e]*share for k,(e,share) in R8["isotope_shares"].items()} for r,row in allocation.items()},
                  redox_scope="Fe ferric fraction in oxide budget, no oxygen fugacity/equilibrium",material_admission=False)
    return result


def solve_task(payload):
    identifier,bulk,geo,sea,salinity,side = payload
    mass=geo["newtonian_mass_kg"]
    targets={name:geo["support"][name]["mass_kg_bounds"][side]/mass for name in ROCKS[:2]}
    targets.update({name:geo["provisional_reserve_mass_boxes_kg"][name][side]/mass for name in ROCKS[2:]})
    targets["ocean"]=sea["mass_kg"][side]/mass
    row=lp(bulk,float(identifier[1]),targets,salinity)
    r0=geo["radius_m"]
    radius=r0+sea["sea_level_m"]
    g=geo["gravity_m_s2"]
    gravity=g*(r0/radius)**2
    air=R8["atmosphere"]["share"]*mass*gravity/(4*np.pi*radius**2)
    ocean_density=sea["mass_kg"][side]/sea["volume_m3"]
    deepest=radius-sea["max_depth_m"]
    overburden=ocean_density*g*r0**2*(1/deepest-1/radius)
    row.update(id=[*identifier,sea["sea_level_m"],salinity,side],atmosphere_comparison_sea_surface_Pa=air,
                deepest_known_rock_surface_Pa=air+overburden,phase_valid=False,
                reason_sea_candidate="strictly preserves wet and dry supports; dated free level remains unknown",
                comparison_R8_prior_excess_pure_water_kg=max(0.,row["water_kg_kg"]-R8["hydrosphere"]["water_mass_fraction_range"][1])*mass)
    return row


def run(output,geo_dir,r8,r10):
    import warnings
    from scipy.optimize import OptimizeWarning
    warnings.filterwarnings("ignore",category=OptimizeWarning,message="Unrecognized options.*threads")
    geo=load(geo_dir/"geography.json")
    if digest(geo_dir/"triangle_ledger.npz")!=geo["provenance"]["triangle_ledger"]:
        raise ValueError("GEOGRAPHIC_LEDGER_SHA")
    if geo["maximum_sampling_area_for_unknown_ocean_m2"]>0:
        raise ValueError("INCOMPLETE_OCEAN_SUPPORT")
    old=load(sealed(r8,"stocks_final.json",R10["R8_manifest"]))
    prior=sealed(r10,"dossier_final/dossier.json",PIN["R10_manifest"])
    from r6env import Task
    tasks=[]
    for name,scenario in old["scenarios"].items():
        for ferric,witness in scenario["ferric"].items():
            if not witness["feasible"]: continue
            for sea,s,side in itertools.product(geo["sea_cases"],SALT["salinity_sensitivity"],(0,1)):
                ident=(name,ferric)
                tasks.append(Task((*ident,sea["sea_level_m"],s,side),(ident,scenario["bulk_kg_per_kg"],geo,sea,s,side)))
    if len(tasks)>PIN["LP"]["budget"]:
        raise ValueError("LP_BUDGET")
    output.mkdir()
    with Executor(solve_task,PIN["LP"]["workers"],PIN["LP"]["budget"],seconds=PIN["LP"]["seconds"]) as pool:
        cases=[value for _,value in pool.map(tasks)]
    passing=[x for x in cases if x["feasible"]]
    spans={}
    for name in OWNERS:
        masses=[x["reservoir_mass_kg_kg"][name]*geo["newtonian_mass_kg"] for x in passing]
        spans[name]=[min(masses),max(masses)] if masses else None
    fingerprints = [passing[i] for i in sorted(set([0,len(passing)//2,len(passing)-1]))] if passing else []
    for selected in fingerprints:
        selected["daughter_production_conditional"]={owner:decay(parents,geo["newtonian_mass_kg"])
                        for owner,parents in isotope_age(selected["isotope_kg_kg"]).items()}
    result=dict(cases=cases,cases_feasible=len(passing),geography=geo,ranges_kg=spans,
                heat_owner="isotopes per parent reservoir; PRE volumetric comparison unadded",
                R10_preserved=dict(sha256=digest(prior),count=len(load(prior)["scenarios"])),
                material_ready=False,physical_epoch=None,Deep="separate",
                unknown_scopes=["reserve material properties and phase chemistry","hydrosphere chemistry away from test salinity",
                                "atmosphere vertical structure and CMB","depth-distributed water and mantle phases","isotope authority for ARCANA"])
    path=output/"dossier.json"
    path.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    publish(output,path,geo_dir/"triangle_ledger.npz")


def publish(output,path,ledger):
    from history import CONTRACT as HISTORY
    result=load(path)
    geo=result["geography"]
    prior=result["R10_preserved"]["sha256"]
    if digest(ledger)!=geo["provenance"]["triangle_ledger"]:
        raise ValueError("LEDGER_SHA")
    packed_ledger=output/"triangle_ledger.npz"
    shutil.copyfile(ledger,packed_ledger)
    files={f.name:{"sha":digest(f)} for f in (path,packed_ledger)}
    step=HISTORY["history"]["chunk_bytes"]
    chunks=sum((f.stat().st_size+step-1)//step for f in (path,packed_ledger))
    if chunks>load(HERE/"marginals_pin.json")["HistoryStore_max_chunks"]:
        raise ValueError("HISTORY_BUDGET")
    hist=Coordinator(output/"history")
    try:
        state=state_digest(result)
        with Executor(prepare,2,chunks,seconds=60) as ex:
            hist.ingest(ex,[(state,output,dict(parents=[],source_lineage=[prior,geo["provenance"]["triangle_ledger"]],
               domain="R11_GEOGRAPHIC_DOSSIER",semantics="stored_exact",canonical_epoch=None,
               files=files,bbox=[-180.,-90.,180.,90.],time=None,anchor=None,
               mask="PRE/D12/G43 per triangle",uncertainty="correlated conditional geometry and compositional boxes"))],"zlib6")
        hist.restore(state,output/"restored")
        if any(digest(output/"restored"/name)!=m["sha"] for name,m in files.items()):
            raise ValueError("HISTORY_RESTORE")
        (output/"receipt.json").write_text(json.dumps(dict(state_id=state,restore_exact=True,sha256=digest(path),files=files,chunks=chunks))+"\n")
    finally:
        hist.db.close()

if __name__=="__main__":
    argv=sys.argv[1:]
    if argv[0]=="publish":
        _,raw,ledger,dest=argv
        dest=Path(dest)
        dest.mkdir()
        file=dest/"dossier.json"
        shutil.copyfile(raw,file)
        publish(dest,file,Path(ledger))
    else:
        run(*(Path(p) for p in argv))
