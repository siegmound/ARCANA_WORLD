"""Invert candidate sea datum with fixed water, salts and atmospheric mass."""
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from numpy.polynomial.legendre import leggauss

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r15"))
from ocean import properties, sea_pressure, gsw, R11, R12, R13, load, sealed

CFG=load(HERE/"contract.json")["ocean"]


def balance(r11,r12,r13):
    geom=load(sealed(r11,"geography/geography.json",R11))
    cert=load(sealed(r12,"gravity_certificate.json",R12))
    parent=load(sealed(r13,"wip/surface_retry/surface.json",R13))
    if gsw.__version__!="3.6.23" or cert["verdict"]!="PASS":
        raise ValueError("OCEAN_RUNTIME_OR_GRAVITY")
    with np.load(sealed(r11,"geography/triangle_ledger.npz",R11)) as data:
        wet=data["ocean_elevation_known"].astype(bool)
        land=data["land"].astype(bool)
        if not np.all(wet^land):
            raise ValueError("OCEAN_SUPPORT_INCOMPLETE")
        z=data["rock_top_elevation_m"]
        omega=data["solid_angle_sr"]
    R,GM=cert["R_reference_m"],cert["GM_m3_s2"]
    values=CFG["depth_checks"]
    rule={q:leggauss(q) for q in values}
    lo,hi=geom["shoreline_interval_m"]
    lo+=CFG["endpoint_margin_m"]
    hi-=CFG["endpoint_margin_m"]
    if lo<=z[wet].max() or hi>=z[land].min():
        raise ValueError("OCEAN_MASK_BRACKET")
    T=CFG["temperature_K"]
    wet_floor,index=np.unique(z[wet],return_inverse=True)
    wet_omega=np.bincount(index,weights=omega[wet])
    land_z,idx=np.unique(z[land],return_inverse=True)
    land_omega=np.bincount(idx,weights=omega[land])

    @lru_cache(maxsize=24)
    def column(level,sa,m_air,molar,spherical,order):
        eta=R+level
        depth=level-wet_floor
        H=float(max(depth))
        base=R+np.r_[land_z,level]
        aw=np.r_[land_omega,wet_omega.sum()]
        rc=8.31446261815324*T/molar
        nodes,weights=rule[order]
        half=(R+100000.-base)/2
        r=base+(nodes[:,None]+1.)*half
        delta=GM*(r-eta)/(eta*r) if spherical else GM/R**2*(r-eta)
        air_factor=np.dot(weights@((r*r/rc)*np.exp(-delta/rc))*half,aw)
        P0=m_air/air_factor

        def hydro(d,state):
            pa=state[0]
            rho,h=properties(sa,T,pa)
            if not 0<=sa<=42 or not -.2<=sea_pressure(pa)<=10000 or T-273.15<gsw.t_freezing(sa,sea_pressure(pa),0.) or not (rho>0 and np.isfinite(h)):
                raise ValueError("OCEAN_EOS_DOMAIN")
            g=GM/(eta-d)**2 if spherical else GM/R**2
            return [rho*g,rho*(eta-d)**2,rho*h*(eta-d)**2]

        ode=solve_ivp(hydro,(0,H),[P0,0.,0.],method="DOP853",rtol=1e-11,atol=1e-7,
                      max_step=H/32,dense_output=True)
        if not ode.success:
            raise ValueError(ode.message)
        pressure,mass,h=ode.sol(depth)
        water=float(wet_omega@mass)
        enthalpy=float(wet_omega@h)
        integral=wet_omega@(depth*(eta**2+eta*(eta-depth)+(eta-depth)**2)/3.)
        ss,ww=rule[order]
        probe=(ss+1.)*H/2
        density,heat=properties(sa,T,ode.sol(probe)[0])
        integrated=np.array([ww@((eta-probe)**2*density),ww@((eta-probe)**2*density*heat)])*H/2
        check=max(abs(integrated/ode.sol(H)[1:]-1.))
        ep=properties(sa,T,np.array([P0,float(max(pressure))]))
        return dict(wet_mass_kg=water,enthalpy_J=enthalpy,wet_volume_m3=float(integral),dry_air_at_sea_Pa=float(P0),
                    deep_Pa=float(max(pressure)),density_kg_m3=ep[0].tolist(),specific_enthalpy_J_kg=ep[1].tolist(),
                    gauss_deepest_relative=float(check),air_mass_reconstructed_kg=float(air_factor*P0))

    cases=[]
    for p in parent["candidate_cases"]:
        water,salt=p["water_liquid_kg"],p["solutes_kg"]
        target=water+salt
        if not np.isclose(target,p["total_ocean_kg"],rtol=1e-12,atol=0):
            raise ValueError("OCEAN_FROZEN_STOCK")
        sa=1000.*salt/target
        air=p["inventories_kg"]["atmosphere"]
        mol=p["molar_mass_dry_air"]

        def invert(spherical):
            def objective(level):
                return column(float(level),sa,air,mol,spherical,values[-1])["wet_mass_kg"]/target-1.
            bracket=objective(lo),objective(hi)
            if not bracket[0]<=0<=bracket[1]:
                return dict(verdict="INFEASIBLE_MASK",bracket_residual=bracket)
            result=float(brentq(objective,lo,hi,xtol=1e-9))
            a=column(result,sa,air,mol,spherical,values[0])
            b=column(result,sa,air,mol,spherical,values[-1])
            check=max(abs(a[key]/b[key]-1.) for key in ("wet_mass_kg","enthalpy_J","dry_air_at_sea_Pa"))
            salt_out=b["wet_mass_kg"]*sa/1000.
            residual=dict(water=(b["wet_mass_kg"]-salt_out)/water-1.,salt=salt_out/salt-1.,
                          air=b["air_mass_reconstructed_kg"]/air-1.,quadrature=check,deepest_column=b["gauss_deepest_relative"])
            if max(map(abs,residual.values()))>CFG["maximum_residual"]:
                raise ValueError("OCEAN_CLOSURE")
            return dict(verdict="PASS_CANDIDATE",sea_level_m=result,bracket_residual=bracket,
                        residual=residual,salt_reconstructed_kg=salt_out,water_reconstructed_kg=b["wet_mass_kg"]-salt_out,**b)

        spherical,constant=invert(True),invert(False)
        cases.append(dict(case=p["case"],liquid_water_kg=water,solutes_kg=salt,air_kg=air,
                          reference_SA_g_kg=sa,spherical=spherical,constant_g_same_spherical_volume=constant,
                          gravity_datum_shift_m=(spherical["sea_level_m"]-constant["sea_level_m"]
                            if spherical["verdict"]==constant["verdict"]=="PASS_CANDIDATE" else None)))
    return dict(cases=cases,shoreline_open_m=geom["shoreline_interval_m"],temperature_K=T,
                phase="manufactured isothermal",air="dry R13 composition; mass conserved, spherical top fixed",
                independent_gravity_sensitivity="constant g vs radially varying gravity; volumes identical by convention; no rotation/shape uncertainty estimate",
                GSW_version=gsw.__version__,P_ref_Pa=101325.,GDH1_load_applied_again=False,physical_admission=False)


if __name__=="__main__":
    out,*inputs=map(Path,sys.argv[1:])
    result=balance(*inputs)
    with out.open("x") as handle:
        json.dump(result,handle,indent=2,allow_nan=False)
        handle.write("\n")
