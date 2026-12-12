"""Bound the top-cap gravity contribution and estimate scoped dry residual energy."""
import sys
from pathlib import Path

import numpy as np
from scipy.integrate import quad_vec
from scipy.optimize import brentq

from baseline import HERE,PARENT,REPO,read,sha,write

sys.path.insert(0,str(HERE.parent/"r6_t0_r28"))
from atmosphere import MOLAR,R,R12,WATER_MOLAR,column,member,sealed

COOLPROP_SHA="e88ef42e81b42e42fdd3bd5b8dc541c729e16cf104f08f7a7a8ed354f65fa418"
NAMES={"N2":"Nitrogen","O2":"Oxygen","Ar":"Argon","CO2":"CarbonDioxide"}


def audit(work):
    folder=work/"thermo-provider"
    pin=read(folder/"identity.json")
    assert pin["digests"]["sha256"]==sha(folder/pin["filename"])==COOLPROP_SHA
    sys.path.insert(0,str(folder/"wheel"))
    import CoolProp as cp
    assert cp.__version__=="7.2.0"
    parent=PARENT/"work"
    r28=read(parent/"atmosphere.json")
    base=REPO.parent
    c26=read(HERE.parent/"r6_t0_r26/contract.json")
    r25=next((base/"ARCANA_R6_T0_R25_DELIVERY_NEW01/github-remote-restore").iterdir())
    candidates={c["candidate_id"]:c for c in read(member(r25,"feasibility_v2.json",c26["R25_GitHub"][0]))["candidates"]}
    r22=next((base/"ARCANA_R6_T0_R22_DELIVERY_NEW01/extracted").iterdir())
    r24=read(HERE.parent/"r6_t0_r24/receipt.json")
    designs={i["id"]:i for i in read(member(r22,"t0_review.json",
          r24["verified_parents"]["22"]["manifest_sha256"]))["alternatives"]}
    r12=next((base/"ARCANA_R6_T0_R12_DELIVERY_NEW01/extracted").iterdir())
    g=read(sealed(r12,"gravity_certificate.json",R12))
    radius,gm=g["R_reference_m"],g["GM_m3_s2"]
    extent=-np.log(1e-5)
    results=[]
    for row in r28["rows"]:
        candidate=candidates[row["id"]]
        design=designs[candidate["scenario"]]["atm"]
        stocks=candidate["dry_species_kg"]
        nd={k:stocks[k]/MOLAR[k] for k in NAMES}
        dry=sum(stocks.values())
        mass=dry+candidate["vapor_kg"]
        dry_mw=dry/sum(nd.values())
        vapor,pressure,profile,state=column({"dry_mass_kg":dry,"dry_molar_mass_kg_mol":dry_mw},
            design,candidate["lapse_K_km"],candidate["vapor_kg"],gm/radius**2,4*np.pi*radius**2,candidate["isothermal_base_depth_m"])
        assert abs(vapor/candidate["vapor_kg"]-1)<1e-8 and abs(pressure/candidate["moist_pressure_Pa"]-1)<1e-12
        ztop=profile.sol(extent)[0]

        def evaluated(items):
            st=cp.AbstractState("HEOS","&".join(NAMES[key] for key in items))
            x=np.array([nd[key] for key in items]); x/=x.sum()
            st.set_mole_fractions(x)
            st.specify_phase(cp.iphase_gas)
            singles=[cp.AbstractState("HEOS",NAMES[k]) for k in items]
            for f in singles:
                f.specify_phase(cp.iphase_gas)
            st.update(cp.DmolarT_INPUTS,1e-7,290.)
            assert abs(st.umolar()-st.umolar_idealgas())<1e-4
            return st,x,singles

        full=evaluated(tuple(NAMES))
        ternary=evaluated(("N2","O2","Ar"))

        def residual(e,t,rho):
            st,x,pure=e
            st.update(cp.DmolarT_INPUTS,rho,t)
            total=st.umolar()-st.umolar_idealgas()
            pure_sum=0.
            for f,frac in zip(pure,x,strict=True):
                f.update(cp.DmolarT_INPUTS,rho*frac,t)
                pure_sum+=frac*(f.umolar()-f.umolar_idealgas())
            return total,total-pure_sum,st.p()/(st.gas_constant()*rho*t)-1

        represented_ternary=sum(nd[k] for k in ("N2","O2","Ar"))/sum(nd.values())
        def integrand(x):
            p,t,_,q,_=state(x,profile.sol(x)[0])
            assert 200<=t<=300 and 0<p<=120000
            kg=mass*np.exp(-x)*(1-q)
            drymol=kg/dry_mw
            dry_partial=p*(1-q)/(1-q+q*dry_mw/WATER_MOLAR)
            rho=dry_partial/(R*t)
            rt,rx,z=residual(ternary,t,rho*represented_ternary)
            if t>=216.592:
                ft,fx,full_z=residual(full,t,rho)
                tail=0.
            else:
                ft=fx=full_z=0.
                tail=kg
            return np.array([drymol*rt*represented_ternary,drymol*rx*represented_ternary,drymol*ft,drymol*fx,
                             tail,kg*abs(z),kg*abs(full_z)])
        layer=candidate["isothermal_base_depth_m"]
        lapse=candidate["lapse_K_km"]
        cuts=[layer]
        if lapse>0:
            cuts += [layer+(design["surface_ref_K"]-k)*1000/lapse for k in (216.592,200.)]
        points=[brentq(lambda x:profile.sol(x)[0]-z,0,extent) for z in cuts if 0<z<ztop]
        values,err=quad_vec(integrand,0,extent,epsrel=5e-9,points=points)
        cap=row["top_cap_mass_kg"]
        results.append({"candidate":row["id"],"dry_N2_O2_Ar_residual_u_J":values[0],
            "dry_N2_O2_Ar_cross_residual_u_J":values[1],
            "dry_four_species_residual_u_J_over_T_ge_216_592_K":values[2],
            "dry_four_species_cross_u_J_over_T_ge_216_592_K":values[3],
            "dry_mass_below_four_species_temperature_screen_kg":values[4],
            "quadrature_error_scale":err,"mass_weighted_dry_N2_O2_Ar_abs_Z_minus_one":values[5]/dry,
            "water_cross_u_J_R28":row["water_dry_cross_second_virial_total_u_J"],
            "water_stock_relative_difference_R27":row["R27_vapor_profile_stock_difference"],
            "water_stock_normalization_R27":row["R27_vapor_normalization_factor"],
            "cap_base_altitude_m":ztop,"top_cap_mass_kg":cap,
            "top_cap_gravitational_energy_bound_J":[cap*gm*ztop/(radius*(radius+ztop)),cap*gm/radius],
            "top_cap_internal_u_J":None,"total_atmosphere_energy_J":None})
    return {"verdict":"PARTIAL_DRY_RESIDUAL_DIAGNOSTIC_AND_CAP_GRAVITY_BOUND","certified_static_total":None,"rows":results,
      "scientific_suitability":{"provider":"CoolProp HEOS 7.2.0 isolated fixed-density gas evaluation. No replacement of IAPWS/GSW phase authority.",
          "dry":"Component fractions from candidate stocks; pure contribution evaluated at partial densities. The cross result is the difference of residual internal energies. Four-species evaluation stops at the conservative CO2 temperature screen.",
          "support":"R25/R28 inherited profiles. This is a fixed-profile sensitivity; no EOS/hydrostatics feedback or new equilibrium solved.",
          "uncertainty":"The cap gravity bound follows only from cap mass, radial support and the R12 potential. Quadrature error and EOS model discrepancy are distinct. No rigorous common caloric error bound for the full five-component mixture is claimed.",
          "open":["water higher cross virials at ARCANA composition","profile feedback and caloric uncertainty",
                  "cap internal energy including composition","condensate","geographic ice","boundary heat and work"]},
      "provider_source_sha256":COOLPROP_SHA,"active_release_source":"https://pypi.org/project/CoolProp/7.2.0/",
      "source":"https://trc.nist.gov/refprop/Documents/Air.pdf","static_vs_transfer":"Static diagnostics only. No execution of transfers."}


if __name__=="__main__":
    w=Path(sys.argv[1])
    write(w/"energy.json",audit(w))
