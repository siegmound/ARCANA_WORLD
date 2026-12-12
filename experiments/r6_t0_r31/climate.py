"""Bind the ratified diagnostic spectrum and audit actual native vertical support."""
from math import pi
from pathlib import Path
import struct
import sys

import numpy as np
from scipy.integrate import quad, trapezoid
from scipy.interpolate import PchipInterpolator

from identity import CODE, FAIR, REPO, read, require, sha, write

R29=REPO.parent/"ARCANA_R6_T0_R29_DELIVERY_NEW01/work/exo_build_corrected/control"
TARGETS=("R25-v2-B-cool_solar_analogue-nominal_balanced","R25-v1-A-warm_stellar_sensitivity-nominal_balanced")


def blackbody():
    T=5772.
    const=0.0143877735383
    cutoff=316.036116751e-9
    bands=[np.power(10,np.log10(a)+np.arange(1024)*(np.log10(b)-np.log10(a))/1024)
           for a,b in ((cutoff,7.5e-7),(7.5e-7,1e-4))]
    integ=[float(trapezoid(1/(1e6*w)**5/np.expm1(const/T/w),w)) for w in bands]
    fraction=np.array(integ)/sum(integ)
    x=const/T/cutoff
    uv=quad(lambda u:u**3/np.expm1(u),x,150,epsabs=1e-13)[0]/(pi**4/15)
    return {"T_K":T,"state":"R31_RATIFIED_EXPERIMENTAL_REFERENCE",
        "namelist":{"NSTARTEMP":1,"STARBBTEMP":T,"NSTARFILE":0,"MINWAVEL_nm":cutoff*1e9},
        "source_bound_bands_m":[[cutoff,7.5e-7],[7.5e-7,1e-4]],"source_trapezoid_points_per_band":1024,
        "fraction_in_native_normalized_bands":fraction.tolist(),
        "full_Planck_fraction_below_native_UV_cutoff":uv,
        "spectral_scope":"Native shortwave band repartition and spectrum-dependent weights. Excluded ultraviolet and an actual stellar spectrum remain separate."}


def native_sigma():
    trace=FAIR/"budget_trace_annual1/model/r30_budget.bin"
    assert sha(trace)==read(FAIR/"budgets.json")["trace_sha256"]
    with trace.open("rb") as f:
        assert struct.unpack("<5i",f.read(20))[:4]==(23040,0,2048,10)
        time,g,*_=struct.unpack("<5d3i",f.read(52))
        thickness=np.frombuffer(f.read(80),"<f8")
    assert time==2700 and abs(thickness.sum()-1.)<1e-12
    return np.r_[0,np.cumsum(thickness)],g,sha(trace)


def candidates():
    source=next((REPO.parent/"ARCANA_R6_T0_R25_DELIVERY_NEW01/github-remote-restore").iterdir())
    license=read(CODE.parent/"r6_t0_r26/contract.json")["R25_GitHub"][0]
    assert sha(source/"MANIFEST.json")==license
    path=source/"feasibility_v2.json"
    assert sha(path)==read(source/"MANIFEST.json")["files"][path.name]
    data=read(path)["candidates"]
    return {c["candidate_id"]:c for c in data},sha(path)


def vertical(row,sigma,g,land,wet_area,land_area,radius):
    A=4*pi*radius**2
    z,p,T,_,q,_=np.array(row["air_profile"]).T
    assert np.all(np.diff(z)>0) and np.all(np.diff(p)<0)
    assert row["ocean"]["status"]=="PASS_CONDITIONAL_LIQUID_STOCK_DATUM"
    src=row["ocean"]["solution"]
    sea=src["sea_level_m"]
    # Preserve the pressure-domain cut and sampled profile. No extrapolation across the cap or below datum.
    log_p=np.log(p)
    height=PchipInterpolator(log_p[::-1],z[::-1],extrapolate=False)
    temp=PchipInterpolator(log_p[::-1],T[::-1],extrapolate=False)
    humidity=PchipInterpolator(log_p[::-1],q[::-1],extrapolate=False)
    pressure=PchipInterpolator(z,log_p,extrapolate=False)
    terrain=land-sea
    tland=np.exp(pressure(terrain))
    tland[~np.isfinite(terrain)]=np.nan
    native= p[0]*sigma
    layers=[]
    for a,b in zip(native[:-1],native[1:],strict=True):
        low=max(a,p[-1])
        assert low<b
        loglo,loghi=np.log([low,b])
        splits=sorted(float(v) for v in log_p if loglo<v<loghi)
        def integrate(f):
            v,err=quad(lambda x:f(x)*np.exp(x)/g,loglo,loghi,points=splits,epsabs=1e-11,epsrel=1e-11)
            return v,err
        water,dw=integrate(humidity)
        dry,dd=integrate(lambda x:1-humidity(x))
        tm,_=integrate(temp)
        tot=(b-low)/g
        layers.append({"native_pressure_Pa":[float(a),float(b)],"represented_pressure_Pa":[float(low),float(b)],
            "represented_height_m":[float(height(loghi)),float(height(loglo))],
            "pressure_weighted_temperature_K":float(tm/tot),"specific_humidity":float(water/tot),
            "dry_kg_m2":dry,"vapor_kg_m2":water,"quadrature_abs_error_kg_m2":dw+dd})
    days=1/32
    stock_v=row["vapor_kg"]
    stock_d=sum(row["dry_species_kg"].values())
    one_dry=A*sum(k["dry_kg_m2"] for k in layers)
    one_vapor=A*sum(k["vapor_kg_m2"] for k in layers)
    return {"witness":row["candidate_id"],"dry_species_kg":row["dry_species_kg"],
        "governed_water_vapor_kg":stock_v,"governed_liquid_kg":row["liquid_kg"],"governed_solutes_kg":row["solutes_kg"],
        "unassigned_ice_reserve_kg":row["ice_reserved_kg"],"native_column_reference_pressure_Pa":p[0],
        "sea_level_m":sea,"sigma":sigma.tolist(),"layers":layers,
        "plane_column_dry_and_vapor_kg":[one_dry,one_vapor],
        "plane_column_minus_governed_kg":[one_dry-stock_d,one_vapor-stock_v],
        "native_difference_cause":"Stock-preserving physics requires actual imported fields, native gravity, spectral transform and cap. The reference column is a conservative pressure rebin within its represented profile.",
        "cap":{"unrepresented_pressure_Pa":[0.,p[-1]],"base_height_m":z[-1],"unresolved_mass_kg":row["unresolved_top_cap_mass_kg"],
           "physical_composition":None,"internal_energy_J":None},
        "initial_clock_proposal":{"model_day":0,"step_s":days*86400,"season":"common diagnostic vernal reference",
                                  "native_stellar_phase_receipt":None},
        "terrain_uncovered_sr":float(land_area[~np.isfinite(tland)].sum()),
        "area_covered_by_wet_reference_columns_sr":float(wet_area.sum()),
        "surface_land_pressure_Pa_extrema":[float(np.nanmin(tland)),float(np.nanmax(tland))],
        "consumer":"Initialization sanity, elevation-dependent surface-pressure support, and candidate cold margin when admitted."},tland


def audit(work, output=None):
    require(work,"WP3")
    old=read(FAIR/"climate.json")
    map_file=FAIR/"source_mapping.npz"
    assert sha(map_file)==old["horizontal"]["mapping_sha256"]
    m=np.load(map_file)
    land,wet=m["land_wet_angle"].T
    assert np.count_nonzero((land>0)&(wet>0))==190
    radius=old["radius_m"]
    relaxed=np.minimum(land,wet)
    reassigned=relaxed.sum()*radius**2
    sigma,g,native_sha=native_sigma()
    refs,catalog=candidates()
    prior29=REPO.parent/"ARCANA_R6_T0_R29_DELIVERY_NEW01/work/climate.json"
    orbit=read(prior29)["R22_analogue_geometry"]
    trace=blackbody()
    packages=[]
    pres=[]
    for witness,design in zip(TARGETS,old["conditional_scenario_design"],strict=True):
        row=refs[witness]
        assert row["scenario"]==design["id"]
        vals,pressures=vertical(row,sigma,g,m["land_elevation_m"],wet,land,radius)
        radiant=design["stellar_flux_W_m2_at_1_AU"]
        vals.update(design=design["id"],diagnostic_flux_W_m2=radiant,
            band_flux_W_m2=[radiant*f for f in trace["fraction_in_native_normalized_bands"]])
        packages.append(vals)
        pres.append(pressures)
    vertical_output = (work if output is None else output) / "vertical_columns.npz"
    np.savez_compressed(vertical_output,cell_ids=m["native_ids"],sigma=sigma,
                        unary_land_reference_pressure_Pa=np.array(pres),land_sr=land,wet_sr=wet,
                        unsupported_binary_assignment_sr=relaxed)
    sources={name:sha(R29/name) for name in ("plasim.x","surfmod.f90","landmod.f90","seamod.f90","plasim.f90","radmod.f90")}
    text=(R29/"surfmod.f90").read_text()
    assert "mpsurfgp('doro',doro,NHOR,1)" in text and "mpsurfgp('dls' ,dls ,NHOR,1)" in text
    assert "make sure, that land sea mask values are 0 or 1" in (R29/"landmod.f90").read_text()
    assert "where(dls(:) < 0.5)" in (R29/"seamod.f90").read_text()
    return {"verdict":"BLOCKED_NATIVE_SOURCE_OWNERSHIP_AND_VERTICAL_IMPORT",
        "candidate_choice":"Nominal balanced in each family, with inherited conditional ocean closure. All other candidates retained.",
        "ratified_spectral_reference":trace,"conditional_witnesses":packages,
        "retained_counts":old["witness_counts"],"historical_epoch":old["SOURCE_epoch"],"stellar_evolutionary_age":None,
        "orbital_design_reference":orbit,"native_import":None,"native_init_verified":False,
        "fractional_SOURCE_support":{"R30_sha256":sha(map_file),"mixed_cells":190,
            "minimum_getting_wrong_owner_under_any_binary_mask_m2":float(reassigned),
            "whole_planet_fraction_minimum":float(reassigned/(4*pi*radius**2)),
            "native_surface_route":"Reads gridpoint geopotential/orography and land/wet mask; applies spectral transform to topography. Land and sea routines take binary/threshold ownership.",
            "unresolved":"Qualified fractional endpoint semantics or an explicitly bounded noncanonical loss contract, with native initialization observations."},
        "vertical_data_sha256":sha(vertical_output),"R25_catalog_sha256":catalog,
        "actual_sigma_trace_sha256":native_sha,"native_reused_sources":sources,
        "R30_temporal_scope":["PASS_ANNUAL_TESTED_BOUNDARY","PASS_SEMIANNUAL_TESTED_BOUNDARIES"],
        "native_geographic_invocations":0,"cryosphere":old["cryosphere"],"canonical":False}


if __name__=="__main__":
    w=Path(sys.argv[1])
    write(w/"climate.json",audit(w))
