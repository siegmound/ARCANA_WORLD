"""Use pinned TEOS-10 Gibbs functions in a manufactured static ocean load audit."""
from functools import lru_cache
import json
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import solve_ivp
import gsw

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import digest,load,sealed

PIN=load(HERE/"gsw_contract.json")
R11="58b3ad08d1e741b84fbfedd6943f4849862cc8d2d9fec064baf7509e784dcd82"
R12="f33ab30ea7acf2d5eed811f7858e994f535a0609580195665fd21c568d4dd243"
R13="470d3aadad2d7d3282dbdce28978885b243bb6963074d2dff23960ac44f73f8d"


def sea_pressure(pa):
    return (pa-101325.)/10000.


def properties(sa,temp_k,pa):
    return gsw.rho_t_exact(sa,temp_k-273.15,sea_pressure(pa)),gsw.enthalpy_t_exact(sa,temp_k-273.15,sea_pressure(pa))


def run(out,r11,r12,r13):
    if gsw.__version__!=PIN["version"]:
        raise ValueError("GSW_PROVIDER_VERSION")
    # Independent roles of published TEOS scalar check and R13 regional boundary.
    rho,h=properties(34.7118,28.7856+273.15,201325.)
    np.testing.assert_allclose([rho,h],[1021.840173185531,115103.2604783763],rtol=5e-12)
    cert=load(sealed(r12,"gravity_certificate.json",R12))
    assert cert["verdict"]=="PASS"
    vol=load(sealed(r13,"wip/surface_retry/surface.json",R13))
    with np.load(sealed(r11,"geography/triangle_ledger.npz",R11)) as d:
        wet=d["ocean_elevation_known"]
        depth=-d["rock_top_elevation_m"][wet]
        omega=d["solid_angle_sr"][wet]
    R,GM=cert["R_reference_m"],cert["GM_m3_s2"]
    T=PIN["temperature_K"]
    H=float(depth.max())
    distinct,index=np.unique(depth,return_inverse=True)
    analytic_volume=omega @ (depth*(R*R+R*(R-depth)+(R-depth)**2)/3.)
    assert abs(analytic_volume/vol["geometry"]["ocean_volume_m3"]-1.)<=PIN["rtol"]
    x32,w32=np.polynomial.legendre.leggauss(PIN["gauss_orders"][0])
    x64,w64=np.polynomial.legendre.leggauss(PIN["gauss_orders"][1])

    @lru_cache(maxsize=6)
    def column(sa,P0):
        def derivatives(depth,state):
            P=state[0]
            r=R-depth
            density,enthalpy=properties(sa,T,P)
            if not np.isfinite((density,enthalpy)).all() or T-273.15<gsw.t_freezing(sa,sea_pressure(P),0.):
                raise ValueError("GSW_WATER_PROPERTY_DOMAIN")
            return [GM/r**2*density,density*r*r,density*enthalpy*r*r]
        solution=solve_ivp(derivatives,(0.,H),[P0,0.,0.],method="DOP853",rtol=PIN["rtol"],atol=1e-7,
                           max_step=H/24,dense_output=True)
        if not solution.success:
            raise ValueError(solution.message)
        p,m,e=solution.sol(distinct)
        def check(x,w):
            d=(x+1.)*H*.5
            P=solution.sol(d)[0]
            dens,ent=properties(sa,T,P)
            factor=w*(R-d)**2*H*.5
            return np.array([factor@dens,factor@(dens*ent)])
        depth_integrals=solution.sol(H)[1:]
        refinement=np.max(abs(check(x64,w64)/check(x32,w32)-1.))
        closure=np.max(abs(check(x64,w64)/depth_integrals-1.))
        if max(refinement,closure)>PIN["rtol_quadrature"]:
            raise ValueError("GSW_QUADRATURE")
        if min(sea_pressure(p))<0 or max(sea_pressure(p))>10000:
            raise ValueError("GSW_PRESSURE_DOMAIN")
        rho0,h0=properties(sa,T,P0)
        rho1,h1=properties(sa,T,p.max())
        return dict(deepest_Pa=float(p.max()),p_dbar_range=[float(sea_pressure(P0)),float(sea_pressure(p.max()))],
                    density_endpoint_kg_m3=[float(rho0),float(rho1)],enthalpy_endpoint_J_kg=[float(h0),float(h1)],
                    mass_kg=float(omega@m[index]),integrated_enthalpy_J=float(omega@e[index]),
                    independent_gauss_relative=float(closure),gauss_32_64_relative=float(refinement))

    reports=[]
    for case in vol["candidate_cases"]:
        pressure=next(a["reference_sea_air_pressure_Pa"] for a in case["atmosphere_curves"] if a["temperature_K"]==T)
        sa=1000*case["solutes_kg"]/case["total_ocean_kg"]
        g=column(sa,pressure)
        uniform=case["ocean_density_kg_m3"]
        base=pressure+uniform*GM*(1/(R-H)-1/R)
        reports.append(dict(case=case["case"],SA_analogue_g_kg=sa,uniform_rho_kg_m3=uniform,
                            uniform_mass_kg=case["total_ocean_kg"],uniform_deepest_Pa=base,
                            compressible=g,mass_mismatch_fraction=g["mass_kg"]/case["total_ocean_kg"]-1.))
    with out.open("x") as handle:
        json.dump(dict(provider_version=gsw.__version__,temperature_K=T,deepest_depth_m=H,wet_volume_m3=float(analytic_volume),
                       scalar_normalized_TEOS_PASS=True,scenario="manufactured isothermal thermal profile on static candidate support",
                       cases=reports,physical_sea_level=None,physical_salinity=None,physical_ocean_thermal_profile=None,
                       GDH1_load_applied_again=False,physical_elapsed_s=0,spatial_salinity_anomaly_data_used=False),
                  handle,indent=2,allow_nan=False)
        handle.write("\n")


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
