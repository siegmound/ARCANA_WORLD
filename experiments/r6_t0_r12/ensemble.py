"""Conditioned Earth-like proposals on the immutable R11 feasible geography."""
import itertools
import json
import math
from pathlib import Path
import shutil
import sys
import warnings

import numpy as np
from scipy.optimize import OptimizeWarning, linprog

from gravity import PIN, digest, load, sealed

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r11"))
from geo_stocks import (ATOMS, Coordinator, Executor, R10, SALT, SETTINGS, decay, isotope_age,
                        lp, prepare, state_digest)
from r6env import Task

SOURCE=load(HERE/"priors.json")


def charge():
    z=SOURCE["seawater"]
    if [r[0] for r in SALT["rows"]]!=z["order"]:
        raise ValueError("TEOS_SPECIES_ORDER")
    mass=np.array([r[1] for r in SALT["rows"]])
    molecular=np.array(z["molar_masses_g_mol"])/1000
    valences=np.array(z["valences"])
    moles=mass/molecular
    eq=float(moles@valences)
    scale=float(moles@abs(valences))
    exact=np.array(z["mole_fraction_times_1e7"],dtype=int)
    if not np.array_equal(exact*valences,[r[2] for r in SALT["rows"]]):
        raise ValueError("TEOS_EXACT_MOLE_CHARGE_TABLE")
    weighted=int(np.asarray(exact)@valences)
    if weighted or sum(exact)!=10000000 or abs(eq)>z["mass_to_mole_charge_tolerance_mol_per_kg_salt"]:
        raise ValueError(f"TEOS_MOLAR_CHARGE:{eq}:{weighted}")
    return dict(mol_charge_per_kg_dry_salts=eq,abs_charged_mol_per_kg_dry_salts=scale,
                normalized_residual=abs(eq)/scale,exact_weighted_TEOS_mole_equivalents=weighted,
                mole_fraction_count=int(sum(exact)),rounded_input_species_mass_roundoff=float(sum(
                    abs(valences)*z["mass_fraction_rounding_half_unit"]/molecular)),
                correction_applied=False)


def fit_problem(E,EB,U,UB,bounds,evec,total,weights,diagnostics):
    n=E.shape[1]
    constraints=[]
    wanted,scale=SOURCE["core_mass_fraction"]
    constraints.append(("core_mass",total["core"],wanted,scale,"core"))
    for e,(target,sd) in SOURCE["core_weight_fraction"].items():
        constraints.append(("core_"+e,evec("core",e)-target*total["core"],0.,sd*wanted,"core"))
    oxide={"Si":2,"Mg":1,"Al":1.5,"Fe":1}
    for e,(target,sd) in SOURCE["mantle_oxide_weight_fraction"].items():
        y=ATOMS[e]/(ATOMS[e]+oxide[e]*ATOMS["O"])
        constraints.append(("mantle_"+e,evec("mantle",e)-target*y*total["mantle"],0.,sd*y*(1-wanted),"mantle"))
    rock=("mantle","continental_crust","oceanic_crust")
    for e,(target,sd) in SOURCE["radiogenic_silicate_bulk_element_fraction"].items():
        S=sum(evec(r,e) for r in rock)-target*sum(total[r] for r in rock)
        constraints.append(("supported_silicate_"+e,S,0.,sd*(1-wanted),"isotope_parent_elements"))
    k=len(constraints)
    inequalities=[]
    rhs=[]
    for j,(name,row,target,scale,group) in enumerate(constraints):
        coeff=weights[group]/scale
        for sign in (-1,1):
            new=np.zeros(n+k+1)
            new[:n]=row*coeff*sign
            new[n+j]=-1.
            inequalities.append(new);rhs.append(target*coeff*sign)
        limit=np.zeros(n+k+1)
        limit[n+j]=1.;limit[-1]=-1.
        inequalities.append(limit);rhs.append(0.)
    b=np.r_[UB,rhs]
    C=np.vstack((np.pad(U,((0,0),(0,k+1))),inequalities))
    # Scale after constructing auxiliary inequalities, including their RHS.
    den=np.maximum(np.max(abs(C),axis=1),abs(b))
    cost=np.r_[np.zeros(n),np.full(k,.01/k),1.]
    fit=linprog(cost,A_eq=np.pad(E,((0,0),(0,k+1))),b_eq=EB,
                A_ub=C/den[:,None],b_ub=b/den,bounds=bounds+[(0.,None)]*(k+1),
                method="highs",options=SETTINGS)
    if fit.success:
        diagnostics.update(max_weighted_deviation=float(fit.x[-1]),cost=float(fit.fun),
            weighted_residuals={name:float((row@fit.x[:n]-target)*weights[group]/scale)
                                for name,row,target,scale,group in constraints})
        fit.x=fit.x[:n]
    return fit


def work(payload):
    warnings.filterwarnings("ignore",category=OptimizeWarning,message="Unrecognized options.*threads")
    family,variant,ref,bulk,total_mass=payload
    diag={}
    fit=lp(bulk,float(ref["id"][1]),ref["target_mass_kg_kg"],ref["id"][3],
         optimizer=lambda *args:fit_problem(*args,SOURCE["variants"][variant],diag))
    if not fit["feasible"]:
        return dict(family=family,variant=variant,result=fit)
    masses=fit["reservoir_mass_kg_kg"]
    a=fit["allocation_kg_per_kg"]
    isotope=fit["isotope_kg_kg"]
    thermal={r:decay(row,total_mass) for r,row in isotope_age(isotope).items()}
    fit.update(conditioned_against_R11=ref["id"],global_H_O_fixed=True,
       material_reference_nominal_atmosphere_Pa=ref["atmosphere_comparison_sea_surface_Pa"],
       rock_ocean_absolute_pressure_proxy_Pa=ref["deepest_known_rock_surface_Pa"],
       core_major_wt={e:a["core"][e]/masses["core"] for e in ("Fe","Ni","Si","O","S","Cr")},
       mantle_oxide_equiv_wt={e:a["mantle"][e]*(1+o*ATOMS["O"]/ATOMS[e])/masses["mantle"]
                              for e,o in {"Si":2,"Mg":1,"Fe":1,"Al":1.5,"Ca":1,"Na":.5}.items()},
       radiogenic_isotopes_by_owner=thermal,local_water_activity=None,phase_fractions=None,
       reserve_material_authority=None,trace_allocation_semantics="LP balance witness for unpriced parameters; physical allocation UNKNOWN",
       atmosphere_scope=SOURCE["atmosphere_source"])
    return dict(family=family,variant=variant,result=fit,fit_diagnostics=diag)


def run(out,r11,r8,certificate):
    charge_check=charge()
    archived=load(sealed(r11,"history_retry/dossier.json",PIN["R11_manifest"]))
    marginal_path=sealed(r11,"marginals.json",PIN["R11_manifest"])
    old=load(sealed(r8,"stocks_final.json",R10["R8_manifest"]))
    g=load(certificate)
    if g["verdict"]!="PASS" or g["authority_hashes"]["author"]!=PIN["author_file_sha256"]:
        raise ValueError("GRAVITY_SCOPED_CERTIFICATE")
    tasks=[]
    for family,s in SOURCE["families"].items():
        baseline=next(r for r in archived["cases"] if r["id"]==[s["stock"],s["ferric"],0.,s["salinity"],s["side"]])
        for variant in SOURCE["variants"]:
            tasks.append(Task((family,variant),(family,variant,baseline,old["scenarios"][s["stock"]]["bulk_kg_per_kg"],
                                               g["derived_mass_total_kg"])))
    with Executor(work,PIN["LP"]["workers"],PIN["LP"]["new_solves_max"],seconds=PIN["LP"]["seconds"]) as pool:
        rows=[v for _,v in pool.map(tasks)]
    data=dict(rows=rows,prior=SOURCE,teos_charge=charge_check,R11_cases_preserved=len(archived["cases"]),
              R11_marginal_sha256=digest(marginal_path),gravity_certificate_sha256=digest(certificate),
              masks=archived["geography"]["provenance"],conditioned_sea_level_m=0.,
              R8_water_ceiling_is_comparator_only=True,material_admission=False,canonical_epoch=None)
    out.mkdir()
    p=out/"ensemble.json"
    p.write_text(json.dumps(data,indent=2,allow_nan=False)+"\n")
    ledger=sealed(r11,"geography/triangle_ledger.npz",PIN["R11_manifest"])
    shutil.copyfile(ledger,out/ledger.name)
    from history import CONTRACT
    files={v.name:{"sha":digest(v)} for v in (p,out/ledger.name)}
    size=CONTRACT["history"]["chunk_bytes"]
    chunks=sum((v.stat().st_size+size-1)//size for v in (p,out/ledger.name))
    store=Coordinator(out/"history")
    try:
        state=state_digest(data)
        with Executor(prepare,2,chunks,seconds=60) as ex:
            store.ingest(ex,[(state,out,dict(parents=[],source_lineage=[PIN["R11_manifest"],digest(certificate)],
                domain="R12_EARTH_LIKE_CANDIDATES",semantics="stored_exact",files=files,
                canonical_epoch=None,time=None,bbox=[-180.,-90.,180.,90.],anchor=None,
                mask="PRE/D12/G43",uncertainty="bounded source cases; no inferred statistical covariance"))],"zlib6")
        store.restore(state,out/"restore")
        if any(digest(out/"restore"/n)!=v["sha"] for n,v in files.items()):
            raise ValueError("HISTORY")
        (out/"receipt.json").write_text(json.dumps(dict(state=state,exact_restore=True,files=files))+"\n")
    finally:
        store.db.close()

if __name__=="__main__":
    run(*(Path(v) for v in sys.argv[1:]))
