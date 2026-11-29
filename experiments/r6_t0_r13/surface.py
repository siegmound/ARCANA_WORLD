"""Static candidate surface, radiogenic accounting, and exact causal archive."""
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import checked,digest,load,sealed,source_identity
from ensemble import charge,Coordinator,Executor,prepare,state_digest,SALT

PIN=load(HERE/"contract.json")
AUTH=load(HERE/"surface_authority.json")
MASS_NUMBERS={"Ca40":40,"Ar40":40,"Pb208":208,"Pb207":207,"Pb206":206}
AMU=1.66053906660e-27


def gas_column(omega,base,outer,mu,rcoef):
    if np.any(base>=outer[0]):
        raise ValueError("ATMOSPHERE_DOMAIN")
    def shape(r):
        return np.exp(-mu/rcoef*(1/outer[1]-1/r))
    def factor(q):
        x,w=np.polynomial.legendre.leggauss(q)
        lower=base
        top=outer[0]
        integral=np.zeros(lower.shape)
        # r is integrated radially within each exact solid angle.
        for i,v in enumerate(x):
            r=(top+lower)/2+v*(top-lower)/2
            integral+=w[i]*shape(r)*r*r/rcoef
        return omega@(integral*(top-lower)/2)
    # The second element is the reference pressure datum, not the upper bound.
    return shape,factor


def isotope_audit(row):
    owned={}
    for owner,nuclides in row["radiogenic_isotopes_by_owner"].items():
        stocks={}
        for name,entry in nuclides.items():
            parents=math.fsum(v["atoms"] for v in entry["product_atoms_and_mass"].values())
            daughter_baryons=math.fsum(MASS_NUMBERS[e]*v["atoms"]
                                      for e,v in entry["product_atoms_and_mass"].items())+4*entry["produced_He4_nuclei"]
            expected=int(name.lstrip("KThU"))*parents
            if abs(daughter_baryons-expected)>1e-12*max(1.,expected):
                raise ValueError("ISOTOPE_BARYON_BALANCE")
            # Parent radionuclides already belong to elemental masses.
            stocks[name]=dict(initial_parent_mass_kg=entry["initial_parent_mass_kg"],
                terrestrial_comparison_parent_kg=entry["comparison_parent_mass_kg"],
                initial_daughter_stock_kg=None,conditional_daughter_production=entry["product_atoms_and_mass"],
                conditional_alpha_count=entry["produced_He4_nuclei"],heat_W=entry["heat_W_at_candidate_210Ma"],
                thermalized_energy_J_over_interval=entry["heat_J_across_210Ma"],decays=parents,
                thermalized_energy_J_per_decay=(entry["heat_J_across_210Ma"]/parents if parents else None),
                actual_transport_kg=None,actual_daughter_inventory=None)
        owned[owner]=stocks
    return owned


def materialize(out,workspace,source,r11,r12):
    world,pre,source_hashes=source_identity(workspace,source)
    spec=source/"R6_INITIAL_WORLD_PHYSICAL_SPECIFICATION.json"
    binding=source/"R6_CANONICAL_INITIAL_STATE_PACKAGE.json"
    source_hashes[spec.name]=checked(spec,AUTH["canonical_spec_sha256"])
    source_hashes[binding.name]=checked(binding,AUTH["canonical_initial_sha256"])
    phys=load(spec)
    unresolved=phys["planetary_baseline"].get("unbound_variable_forcings",[])
    # Bind actual lineage rather than filling frozen unknowns.
    cert=load(sealed(r12,"gravity_certificate.json",PIN["R12_manifest"]))
    if cert["verdict"]!="PASS" or cert["authority_hashes"]["original_gate"]!=PIN["T0_R_D"]:
        raise ValueError("SCOPED_GRAVITY_AUTHORITY")
    dossier=load(sealed(r12,"ensemble_retry/ensemble.json",PIN["R12_manifest"]))
    geo=load(sealed(r11,"geography/geography.json",PIN["R11_manifest"]))
    mesh=sealed(r11,"geography/triangle_ledger.npz",PIN["R11_manifest"])
    old_cases=load(sealed(r11,"history_retry/dossier.json",PIN["R11_manifest"]))["cases"]
    case_index={tuple(x["id"]):x for x in old_cases}
    R=cert["R_reference_m"]
    mu=cert["GM_m3_s2"]
    mass=cert["derived_mass_total_kg"]
    atol=PIN["surface"]["closure_tol"]
    if geo["maximum_sampling_area_for_unknown_ocean_m2"]:
        raise ValueError("ABSOLUTE_LOAD_REQUIRES_KNOWN_OCEAN_SUPPORT")
    with np.load(mesh) as z:
        omega=z["solid_angle_sr"]
        elevation=z["rock_top_elevation_m"]
        land=z["land"].astype(bool)
        wet=z["ocean_elevation_known"].astype(bool)
        owner=z["crust_owner"]
        support=z["PRE_D12"].astype(bool)
        parent=z["parent_cell"]
    if not np.all(land^wet) or abs(omega.sum()/(4*math.pi)-1)>atol:
        raise ValueError("GEOGRAPHIC_SUPPORT")
    if np.any(elevation[wet]>0) or np.any(elevation[land]<0):
        raise ValueError("SEA_DATUM_MISMATCH")
    rock=R+elevation
    base=np.where(land,rock,R)
    volume=float(omega[wet]@((R-rock[wet])*(R*R+R*rock[wet]+rock[wet]**2)/3))
    reference=next(x for x in geo["sea_cases"] if x["sea_level_m"]==0)
    if abs(volume/reference["volume_m3"]-1)>atol:
        raise ValueError("OCEAN_VOLUME")
    snapshot={}
    cases=[]
    seawater_charge=charge()
    memo={}
    for candidate in dossier["rows"]:
        row=candidate["result"]
        if not row["feasible"]:
            raise ValueError("R12_CONDITIONAL_SET")
        name=candidate["family"]+"_"+candidate["variant"]
        legacy=case_index[tuple(row["conditioned_against_R11"])]
        masses={r:v*mass for r,v in row["reservoir_mass_kg_kg"].items()}
        if abs(math.fsum(masses.values())/mass-1)>atol:
            raise ValueError("TOTAL_MASS")
        crust={}
        for entry in ("oceanic_crust","continental_crust"):
            v=geo["support"][entry]["volume_m3"]
            rho=masses[entry]/v
            bounds=geo["support"][entry]["density_kg_m3"]
            if not bounds[0]*(1-atol)<=rho<=bounds[1]*(1+atol):
                raise ValueError("CRUSTAL_MASS_DENSITY")
            crust[entry]=dict(volume_m3=v,density_kg_m3=rho,mass_kg=masses[entry])
        for entry in ("transitional_reserve","unknown_reserve"):
            if masses[entry]<=0: raise ValueError("RESERVE_MASS")
            crust[entry]=dict(volume_m3=None,density_kg_m3=None,mass_kg=masses[entry],
                              scope="conditional stock; physical properties UNKNOWN")
        salt=row["solutes_kg_kg"]*mass
        pure=row["water_kg_kg"]*mass
        if abs((salt+pure)/masses["ocean"]-1)>atol or abs(
          sum(row["salt_elements_kg_kg"].values())*mass/salt-1)>atol:
            raise ValueError("SEA_SOLUTE_MASS")
        rho=masses["ocean"]/volume
        air=row["allocation_kg_per_kg"]["atmosphere"]
        n=math.fsum(air[e]/AUTH["dry_molar_mass_kg_mol"][e] for e in AUTH["dry_molar_mass_kg_mol"])
        mixture=math.fsum(air[e] for e in AUTH["dry_molar_mass_kg_mol"])/n
        P=[]
        for temp in PIN["surface"]["candidate_temperature_K"]:
            key=(temp,masses["atmosphere"],mixture)
            if key not in memo:
                K=AUTH["R_J_mol_K"]*temp/mixture
                shape,factor=gas_column(omega,base,np.array([R+PIN["surface"]["top_altitude_m"],R]),mu,K)
                high,low=factor(48),factor(24)
                pressure=masses["atmosphere"]/high
                err=abs(pressure*low/masses["atmosphere"]-1)
                dr=1.
                dP=pressure*(shape(R+dr)-shape(R-dr))/(2*dr)
                expected=-pressure*mu/(K*R*R)
                if err>atol or abs(dP/expected-1)>1e-7:
                    raise ValueError("HYDROSTATIC_MASS_OR_DERIVATIVE")
                surface=pressure*shape(base)
                memo[key]=(surface,dict(temperature_K=temp,reference_sea_air_pressure_Pa=pressure,
                   mass_quadrature_relative=err,hydrostatic_derivative_relative=abs(dP/expected-1),
                   upper_envelope_pressure_Pa=float(pressure*shape(R+PIN["surface"]["top_altitude_m"]))))
            ats,check=memo[key]
            loadrock=ats+np.where(wet,rho*mu*(1/rock-1/R),0.)
            snapshot[name+f"_rock_{temp}"]=loadrock
            snapshot[name+f"_interface_{temp}"]=ats
            P.append(dict(**check,max_rock_Pa=float(loadrock.max()),min_rock_Pa=float(loadrock.min())))
        cases.append(dict(case=name,inventories_kg=masses,crust=crust,water_liquid_kg=pure,solutes_kg=salt,
                total_ocean_kg=masses["ocean"],ocean_density_kg_m3=rho,molar_mass_dry_air=mixture,
                GEOMETRIC_LAND_MASK_preserved=True,atmosphere_curves=P,
                radiogenics=isotope_audit(row),paleo_atmosphere_admitted=False,
                R11_witness_compatibility=legacy["id"]))
    result=dict(candidate_cases=cases,geometry=dict(ocean_volume_m3=volume,sea_surface_datum_m=0.,
                 source_hashes=source_hashes,canonical_scope=phys["initial_geography"].get("sea_level_datum"),
                 unbound_forcings=unresolved,geometry_work_executed=False,no_second_GDH1_load=True),
                air_scope=AUTH["air_model"],epoch=None,
                paleo_proxy_status="Terrestrial near-Triassic/Jurassic CO2 sensitivity literature is paleoproxy context, no ARCANA age-specific climate/air authority",
                salinity_charge=seawater_charge,scientific_material_admission=False,Deep_separate=True,
                prior_sha256=[PIN["R11_manifest"],PIN["R12_manifest"],digest(mesh)])
    out.mkdir()
    np.savez_compressed(out/"surface_loads.npz",parent_cell=parent,crust_owner=owner,PRE_D12=support,wet=wet,**snapshot)
    p=out/"surface.json"
    p.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    from history import CONTRACT
    entries=[p,out/"surface_loads.npz"]
    files={f.name:{"sha":digest(f)} for f in entries}
    n=CONTRACT["history"]["chunk_bytes"]
    chunks=sum((f.stat().st_size+n-1)//n for f in entries)
    hist=Coordinator(out/"history")
    try:
        state=state_digest(result)
        with Executor(prepare,2,chunks,seconds=60) as ex:
            hist.ingest(ex,[(state,out,dict(parents=[],source_lineage=result["prior_sha256"],domain="R13_STATIC_CANDIDATE_SURFACE",
               semantics="stored_exact",files=files,canonical_epoch=None,time=None,bbox=[-180.,-90.,180.,90.],
               anchor=None,mask="PRE/D12/G43 source per triangle",uncertainty="conditional density and atmosphere columns"))],"zlib6")
        hist.restore(state,out/"restored")
        if any(digest(out/"restored"/name)!=rec["sha"] for name,rec in files.items()):
            raise ValueError("HISTORY_RESTORE")
        (out/"receipt.json").write_text(json.dumps(dict(state_id=state,files=files,byte_exact=True,chunks=chunks))+"\n")
    finally:
        hist.db.close()


if __name__=="__main__":
    materialize(*(Path(v) for v in sys.argv[1:]))
