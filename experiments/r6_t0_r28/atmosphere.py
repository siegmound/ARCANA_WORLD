"""Reweight published water-gas pair virials over the governed T0 profiles."""
import json
from pathlib import Path
import re
import sys

import numpy as np
from scipy.integrate import quad_vec
from scipy.optimize import brentq

from baseline import HERE,PARENT,REPO,read,sha

sys.path.insert(0,str(HERE.parent/"r6_t0_r26"))
from energy import MOLAR,R12,WATER_MOLAR,column,member,sealed

R=8.314472
PAIRS={"Ar":((96.1591,-.31),(-211.074,-.82),(-96.4425,-2.24),(-12.6006,-4.60)),
       "N2":((67.595,-.24),(-249.83,-1.06),(-204.38,-3.22)),
       "O2":((124.605,-.33),(-214.421,-.73),(-102.818,-2.03),(-22.36,-4.07)),
       "CO2":((47.54,-.126),(-658.04,-1.34),(-3969.1,-3.75),(-24225.,-7.6))}
SOURCES={
    "nasa-thermo.inp":("https://github.com/nasa/cea/blob/2f79a64/data/thermo.inp","fa7746572952d74e249e818a82a35c113829742fb421a308e167185528884363"),
    "Harvey-Huang.pdf":("https://doi.org/10.1007/s10765-007-0197-8","96620f5f8c407b21b06820642b99b0b81a2e03048683552653ca1eb7beb6f6b3"),
    "Wheatley-Harvey.pdf":("https://doi.org/10.1063/1.3574345","a4903d571eddbc70177e1f3e58ae576577e87c2672fc756bb8b4399776716618")}


def virial(temperature,pair,derivative=False):
    return sum(c*(temperature/100)**p * (p/temperature if derivative else 1)
               for c,p in PAIRS[pair])*1e-6


def nasa(path):
    lines=path.read_text().splitlines()
    result={}
    for species in PAIRS:
        [i]=[i for i,line in enumerate(lines) if re.match(rf"^{species}\s{{2,}}\S",line)]
        interval=lines[i+2]
        if not re.match(r"\s*200\.000\s+1000\.0007",interval):
            raise ValueError(f"{species} lost its 200–1000 K fit")
        tokens=re.findall(r"[-+]?\d\.\d+D[-+]\d\d",lines[i+3]+lines[i+4][:32])
        if len(tokens)!=7:
            raise ValueError("NASA coefficient record mismatch")
        result[species]=[float(t.replace("D","e")) for t in tokens]
    return result


def sensible(temperature, coefficients):
    ref=273.15
    a,b,c,d,e,f,g=coefficients
    return R*(-a*(1/temperature-1/ref)+b*np.log(temperature/ref)+(c-1)*(temperature-ref)
             +d*(temperature**2-ref**2)/2+e*(temperature**3-ref**3)/3
             +f*(temperature**4-ref**4)/4+g*(temperature**5-ref**5)/5)


def audit(work):
    s=work/"sources"
    for path,(_,digest) in SOURCES.items():
        if sha(s/path)!=digest:
            raise ValueError("Thermodynamic data drift")
    coeff=nasa(s/"nasa-thermo.inp")
    check=[]
    for t,b_air,b_co2 in ((200,-78.49,-636.2),(250,-47.41,-301.1),(300,-29.57,-179.8)):
        standard={"N2":.78135,"O2":.20948,"Ar":.00917}
        air=sum(x*virial(t,name) for name,x in standard.items())*1e6
        co2=virial(t,"CO2")*1e6
        delta=.002
        derivative=max(abs(virial(t,name,True)-(virial(t+delta,name)-virial(t-delta,name))/(2*delta))
                       for name in PAIRS)
        if abs(air-b_air)>.03 or abs(co2-b_co2)>.12 or derivative>1e-13:
            raise ValueError(f"Published virial/reference reproduction drift {t,air,co2,derivative}")
        check.append([t,air,co2,derivative])

    base=REPO.parent
    c26=read(HERE.parent/"r6_t0_r26/contract.json")
    r25=next((base/"ARCANA_R6_T0_R25_DELIVERY_NEW01/github-remote-restore").iterdir())
    rows=read(member(r25,"feasibility_v2.json",c26["R25_GitHub"][0]))["candidates"]
    selected={c["candidate_id"]:c for c in rows if c["air"]=="PASS_CONDITIONAL_PRESSURE_RH_VAPOR"}
    r22=next((base/"ARCANA_R6_T0_R22_DELIVERY_NEW01/extracted").iterdir())
    r24=read(HERE.parent/"r6_t0_r24/receipt.json")
    design={c["id"]:c for c in read(member(r22,"t0_review.json",
         r24["verified_parents"]["22"]["manifest_sha256"]))["alternatives"]}
    r12=next((base/"ARCANA_R6_T0_R12_DELIVERY_NEW01/extracted").iterdir())
    gravity=read(sealed(r12,"gravity_certificate.json",R12))
    radius,gm=gravity["R_reference_m"],gravity["GM_m3_s2"]
    report=read(PARENT/"work/energy.json")
    records=[]
    for energy in report["rows"]:
        candidate=selected[energy["candidate_id"]]
        atm=design[candidate["scenario"]]["atm"]
        stocks=candidate["dry_species_kg"]
        dry=sum(stocks.values())
        mol=sum(kg/MOLAR[name] for name,kg in stocks.items())
        mw=dry/mol
        mass=dry+candidate["vapor_kg"]
        vapor,surface,profile,state=column({"dry_mass_kg":dry,"dry_molar_mass_kg_mol":mw},atm,
            candidate["lapse_K_km"],candidate["vapor_kg"],gm/radius**2,4*np.pi*radius**2,candidate["isothermal_base_depth_m"])
        if abs(surface/candidate["moist_pressure_Pa"]-1)>1e-12 or abs(vapor/candidate["vapor_kg"]-1)>1e-8:
            raise ValueError("R25 profile replay did not reproduce stock/pressure")

        def integrand(z):
            p,t,_,q,_=state(z,profile.sol(z)[0])
            if not 200<=t<=300 or not 0<p<=120000:
                raise ValueError("Outside dilute virial application")
            dm=mass*np.exp(-z)
            n_w=q/WATER_MOLAR
            n_i={k:(1-q)*m/dry/MOLAR[k] for k,m in stocks.items()}
            n_total=sum(n_i.values())+n_w
            density=p/(R*t)
            x_w=n_w/n_total
            # Cross-only residual Helmholtz R*T*n*2*xw*xi*Bij.
            factor=dm*2*R*t*density*x_w
            internal={k:-factor*t*n_i[k]*virial(t,k,True) for k in n_i}
            pv={k:factor*n_i[k]*virial(t,k) for k in n_i}
            dry_energy=[dm*n_i[k]*sensible(t,coeff[k]) for k in n_i]
            return np.array([*dry_energy,*internal.values(),*pv.values()])

        extent=-np.log(1e-5)
        lapse=candidate["lapse_K_km"]
        layer=candidate["isothermal_base_depth_m"]
        targets=[layer]
        if lapse>0:
            targets += [layer+(atm["surface_ref_K"]-f)*1000/lapse for f in (273.16,200.)]
        points=[brentq(lambda z:profile.sol(z)[0]-h,0,extent) for h in targets if 0<h<profile.sol(extent)[0]]
        values,err=quad_vec(integrand,0,extent,epsrel=5e-10,points=points)
        dry_u,water_cross,cross_pv=np.split(values,3)
        records.append({"id":energy["candidate_id"],"dry_mole_fractions":energy["dry_mole_fraction"],
                        "dry_sensible_NASA_J":dict(zip(stocks,dry_u,strict=True)),
                        "dry_sensible_total_J":sum(dry_u),"dry_R27_sensitivity_J":energy["dry_rigid_rotor_sensible_u_J"],
                        "water_dry_cross_second_virial_partial_u_J":dict(zip(stocks,water_cross,strict=True)),
                        "water_dry_cross_second_virial_total_u_J":sum(water_cross),
                        "cross_pressure_volume_correction_J":sum(cross_pv),"quadrature_error_scale_J":err,
                        "R27_vapor_u_J":energy["vapor_u_J"],"R27_liquid_u_J":energy["liquid_u_J"],
                        "R27_gravitational_J":energy["resolved_gravitational_J"],
                        "R27_vapor_profile_stock_difference":energy["profile_stock_relative_difference"],
                        "R27_vapor_normalization_factor":energy["vapor_energy_stock_normalization"],
                        "top_cap_mass_kg":energy["top_cap_mass_kg"],
                        "top_cap_areal_mean_u_J_per_kg_needed":True,"top_cap_energy_J":None,
                        "dry_dry_and_higher_order_mixture_u_J":None,"total_u_J":None,
                        "ice_u_J":None,"condensate_u_J":None,"executed_transfer_kg":0,"boundary_energy_J":None})
    if len(records)!=18:
        raise ValueError("Inherited cohort drift")
    return {"verdict":"PARTIAL_COMPOSITION_AWARE_CROSS_SECOND_VIRIAL", "static_total":"BLOCKED",
            "transfer_conservation":"NOT_EXECUTED", "sources":SOURCES,"verification":check,"NASA9_cp_coefficients":coeff,
            "rows":records,
            "suitability":{"GSW_IAPWS":"Reuse pinned R27 phase-referenced liquid, water-vapor and ice results without repeating the sweep.",
              "pair_virials":"First-principles pure-species pair correlations are within their T range. Evaluation is a dilute, fixed-profile leading-order diagnostic at the actual ARCANA composition. Terrestrial fractions are used only for the published control.",
              "GERG_REFPROP":"Coverage of named species is insufficient to qualify low-pressure humid-air residual caloric derivatives for the exact mixture. Dry-dry and ternary interactions, higher virials and profile feedback remain open.",
              "uncertainty":"The source provides uncertainty in B and some enthalpy coefficients. No tightly validated absolute bound for all pair derivatives, higher virials or the unobserved cap is bound here. Quadrature error measures numerical integration only.",
              "energy":"The EOS pressure-volume correction is tracked separately. Reference dry sensible energy is relative to 273.15 K and inherited vapor uses the water triple-point reference."}}


if __name__=="__main__":
    work,target=map(Path,sys.argv[1:])
    report=audit(work)
    with target.open("x") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write("\n")
