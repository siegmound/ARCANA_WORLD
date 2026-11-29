"""Evaluate scoped thermochemical and thermal coupons, never a planetary trajectory."""
import json
import math
from pathlib import Path
import sys

import numpy as np

from ensemble import Executor, Task, ATOMS, R10
from gravity import PIN, digest, load, sealed, source_identity

HERE=Path(__file__).resolve().parent
Q=load(HERE/"physics_pin.json")
EOS_CORE={"Fe","Ni","Si","O","S","C","H"}
EOS_MANTLE={"Mg":1.,"Fe":1.,"Si":2.,"Al":1.5,"Ca":1.,"Na":.5}


def map_inventory(row):
    owners=row["allocation_kg_per_kg"]
    mantle=owners["mantle"]
    oxygen=math.fsum(mantle[e]*v*ATOMS["O"]/ATOMS[e] for e,v in EOS_MANTLE.items())
    if oxygen>mantle["O"]:
        raise ValueError("FERROUS_REDUCTION_O_DEFICIT")
    included={e:mantle[e] for e in EOS_MANTLE}|{"O":oxygen}
    residual={e:q-included.get(e,0.) for e,q in mantle.items()}
    core=owners["core"]
    return dict(mantle_EOS_kg_kg=included,mantle_sidecar_kg_kg=residual,
                mantle_omitted_mass_fraction=math.fsum(residual.values())/sum(mantle.values()),
                core_EOS_kg_kg={e:core[e] for e in sorted(EOS_CORE)},
                core_sidecar_kg_kg={e:q for e,q in core.items() if e not in EOS_CORE},
                core_omitted_mass_fraction=sum(q for e,q in core.items() if e not in EOS_CORE)/sum(core.values()),
                exact_inventory_reconstruction=all(abs(v-included.get(e,0.)-residual[e])<=1e-15 for e,v in mantle.items()),
                mass_fraction_omission_is_not_property_uncertainty=True,redistribution=False)


def slb(payload):
    import warnings
    from scipy.optimize import OptimizeWarning
    sys.path.insert(0,str(HERE.parent/"r6_t0_r4"))
    sys.path.insert(0,str(HERE.parent/"r6_r3"))
    from chemistry import Pool, NoBudget, solve, Rgas
    from burnman.utils.chemistry import atomic_masses
    warnings.filterwarnings("ignore",category=OptimizeWarning)
    p,t,seed,s=payload
    pool=Pool("SLB_2011",NoBudget())
    elements=("Mg","Fe","Si","Al","Ca","Na")
    mol=np.array([s[e]/atomic_masses[e] for e in elements])
    mol/=mol[2]
    pool.b=mol
    pool.As=pool.A/mol[:,None]
    pool.bulkO=sum(mol[i]*EOS_MANTLE[e] for i,e in enumerate(elements))
    pool.bulk_mass=float(sum(mol[i]*atomic_masses[e] for i,e in enumerate(elements))+pool.bulkO*atomic_masses["O"])
    try:
        v=solve(pool,p*1e9,t,seed)
        if not v["pass_local"]:
            return v
        values=dict(G=0.,H=0.,S=0.,V=0.)
        for phase in v["phases"]:
            group=next(x for x in pool.groups if x["name"]==phase["name"])
            amounts=np.zeros(len(group["allowed"]))
            amounts[phase["endmember_indices"]]=phase["amounts"]
            props=pool.phase_values(group,amounts,properties=True)
            for k,name in (("G","molar_gibbs"),("H","molar_enthalpy"),("S","molar_entropy"),("V","molar_volume")):
                values[k]+=sum(amounts)*props[name]
        identity=abs(values["H"]-values["G"]-t*values["S"])/max(abs(values["G"]),abs(values["H"]),1.)
        if identity>1e-10 or values["V"]<=0:
            raise ValueError("GHS_IDENTITY")
        v.update(extensive=values,identity=identity,density=pool.bulk_mass/values["V"],mapped_mass=pool.bulk_mass)
        return v
    except (ValueError,RuntimeError,AssertionError) as exc:
        return dict(pass_local=False,reason=repr(exc))


def reduce_properties(stock):
    p=Q["SLB"]
    tasks=[Task(tuple(x),(*x,stock)) for x in p["points"]]
    with Executor(slb,p["fixed_workers"],p["budget"],seconds=p["seconds"]) as ex:
        results=[dict(point=x,**row) for x,(_,row) in zip(p["points"],ex.map(tasks),strict=True)]
    center,rep,pp,pm,tp,tm=results[:6]
    deriv=None
    if all("extensive" in v for v in (center,rep,pp,pm,tp,tm)):
        G0,R,Pa,Pb,Ta,Tb=[r["extensive"] for r in (center,rep,pp,pm,tp,tm)]
        rel=lambda a,b:abs(a-b)/max(abs(a),abs(b),1e-20)
        dgp=(Pa["G"]-Pb["G"])/2e8
        dgt=(Ta["G"]-Tb["G"])/4
        vt=(Ta["V"]-Tb["V"])/4
        vp=(Pa["V"]-Pb["V"])/2e8
        sp=(Pa["S"]-Pb["S"])/2e8
        cp=(Ta["H"]-Tb["H"])/4
        deriv=dict(Cp_J_kg_K=cp/center["mapped_mass"],alpha_K_inverse=vt/G0["V"],
            KT_Pa=(-G0["V"]/vp if vp<0 else None),Maxwell_relative=rel(vt,-sp),
            envelope_V_relative=rel(dgp,G0["V"]),envelope_S_relative=rel(dgt,-G0["S"]),
            independent_seed_relative_G=rel(R["G"],G0["G"]))
        deriv["single_stencil_pass"]=cp>0 and vp<0 and deriv["Maxwell_relative"]<=p["Maxwell_relative"] and max(
          deriv["envelope_V_relative"],deriv["envelope_S_relative"])<=p["envelope_relative"]
    return dict(rows=results,differential=deriv,coherent_phase_transitions_qualified=False,
                extrapolate=False,scope="conditional ferrous oxide reduction; excluded oxygen/geochemical species preserved")


def columns(g43,reference_mass,dossier):
    sha=load(HERE.parent/"r6_t0_r9/pin.json")["G43_manifest"]
    mesh=sealed(g43,"T0_THERMAL_SOURCE_PACKET.npz",sha)
    by_owner={}
    with np.load(mesh) as z:
        d=z["depth_m"]
        rows=dict(zip(z["pre_fields"],z["pre_records"].T,strict=True))
        admiss=(z["D12_node_support"]=="ALL_ADMITTED")
        cp_m=rows["mantle_cp_j_kg_k"]
        depth=d[:,None]
        crust=rows["crust_thickness_m"]
        P=(PIN["gravity"]["g"]*(rows["crust_density_kg_m3"]*np.minimum(depth,crust)
                     +np.maximum(0,depth-crust)*rows["mantle_density_kg_m3"]))/1e9
        T=z["numeric_column_temperature_K"]
        use=admiss&(depth>crust)&np.isfinite(P)&np.isfinite(T)&(P>=.5)&(P<=2.)
        p=P[use]
        tmp=T[use]
        water_cases=[]
        for water in Q["water"]["Hirschmann_2006_analogue_ppm"]:
            # Katz incipient melting X_l = X_bulk/D, with saturation cap.
            wl=np.minimum(water*1e-4/.01,12*p**.6+p)
            solidus=1085.7+132.9*p-5.1*p*p+273.15-43*wl**.75
            margin=Q["water"]["Katz_margin_K"]
            water_cases.append(dict(local_water_ppm=water,bounded_below_hydrous_analogue=int((tmp<solidus-margin).sum()),
                         above_hydrous_analogue_with_margin=int((tmp>solidus+margin).sum()),
                         ambiguous=int((abs(tmp-solidus)<=margin).sum()),points=len(tmp)))
        for name,kind in (("oceanic",rows["owner_domain_id"]==1),("continental",rows["owner_domain_id"]>=3)):
            support=np.flatnonzero(admiss&kind&np.isfinite(rows["lab_depth_m"])&np.isfinite(rows["surface_temperature_k"])&np.isfinite(cp_m)&(cp_m>0))
            ordered=support[np.argsort(rows["surface_heat_flow_w_m2"][support],kind="stable")]
            k=int(ordered[len(ordered)//2])
            profile=np.where(np.isfinite(T[:,k]),T[:,k],z["conditional_below_LAB_temperature_K"][:,k])
            values=[]
            for i in range(d.size):
                if not np.isfinite(profile[i]): continue
                values.append(dict(depth_m=float(d[i]),temperature_K=float(profile[i]),lithostatic_load_GPa=float(P[i,k]),
                    branch="PRE_COLUMN" if np.isfinite(T[i,k]) else "G43_BELOW_LAB_CONDITIONAL"))
            by_owner[name]=dict(g43_node_id=int(z["node_id"][k]),top_boundary_temperature_K=float(profile[0]),
                  heat_flow_W_m2=float(rows["surface_heat_flow_w_m2"][k]),LAB_m=float(rows["lab_depth_m"][k]),profile=values)
    heat=[]
    for s in dossier["rows"]:
        row=s["result"]
        if row["feasible"]:
            power={r:sum(x["heat_W_at_candidate_210Ma"] for x in n.values()) for r,n in row["radiogenic_isotopes_by_owner"].items()}
            local_stock=row["allocation_kg_per_kg"]["mantle"]["H"]/row["reservoir_mass_kg_kg"]["mantle"]
            heat.append(dict(name=[s["family"],s["variant"]],powered_by_owner_W=power,
               global_mantle_H_element_mass_fraction=local_stock,local_water_distribution="UNKNOWN",PRE_heat_added=False))
    return dict(column_profiles=by_owner,reference_total_mass=reference_mass,shallow_hydrous_screen=water_cases,
        hydrous_sensitivity_changes_no_stock=True,geometry_digest=digest(mesh),ocean_atmosphere_pressure_prescribed_by_ensemble=True,
        property_uncertainty_distinct_from_geometry=True,heat=heat,global_thermal_profile_admitted=False,
        CMB_temperature_K_sensitivity=Q["CMB"]["candidate_temperature_K"],CMB_contact_law=None,
        CMB_geometry=None)


def run(out,root,source,r11,r8,g43,ensemble,gcert,ecam):
    from dossier import mantle_gate
    from r7_science import olivine
    if digest(ecam)!=Q["ECAM_pdf_sha256"]:
        raise ValueError("ECAM_SOURCE")
    source_identity(root,source)
    t=load(ensemble)
    maps={x["family"]+"/"+x["variant"]:map_inventory(x["result"]) for x in t["rows"] if x["result"]["feasible"]}
    if not all(m["exact_inventory_reconstruction"] for m in maps.values()):
        raise ValueError("EOS_REDUCTION_MASS")
    properties=reduce_properties(maps["nominal/balanced"]["mantle_EOS_kg_kg"])
    pressure,laboratory_t=2e9,1573
    ol=[olivine(50e6,pressure,laboratory_t,.001,h,"olivine_HK03_comparison") for h in (0,1000)]
    deep=mantle_gate(r8)
    result=dict(reduction=maps,SLB_2011=properties,
          core={"ECAM_preprint_sha256":digest(ecam),"scope":"promising Fe-Ni-S-Si-O-C-H but no matching weights, uncertainty and reproducible common-phase EOS identified in the consulted record",
                "separate_providers":["K14","Wei","Zhai","Dorogokupets","ATI liquid","ECAM"],"planetary_EOS":False,
                "refits_or_offsets":0,"atomistic_runs":0,"R11_authority_sha256":digest(sealed(r11,"thermo.json",PIN["R11_manifest"]))},
          mantle_deep=deep,thermal=columns(g43,load(gcert)["derived_mass_total_kg"],t),
          rheology={"olivine_only_Pa_s":[r["scalar_secant_Pa_s"] for r in ol],
                    "conditions":{"pressure_Pa":pressure,"T_K":laboratory_t,"strain_law_water_H_per_millionSi":[0,1000],
                                  "note":"local laboratory stress/grain proxy, distinct from H2O ppm melting screen"},
                    "assemblage_viscosity":None,"missing":"phase laws and fractions on a common compositional/support domain"},
          admission=False)
    def scalar(value):
        if isinstance(value,np.generic):
            return value.item()
        raise TypeError(type(value).__name__)
    out.write_text(json.dumps(result,indent=2,allow_nan=False,default=scalar)+"\n")

if __name__=="__main__":
    run(*(Path(v) for v in sys.argv[1:]))
