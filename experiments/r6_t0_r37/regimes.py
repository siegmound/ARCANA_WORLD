"""R37 independent stress/invariant readback and mechanism maps; no physical solve."""
from pathlib import Path
import math
import sys
import numpy as np
from scipy.optimize import brentq

CODE=Path(__file__).resolve().parent
sys.path.insert(0,str(CODE.parent/"r6_t0_r36"))
from nonlinear import REPO,PARENT,Model,read,sha,write,exact_inventory,R,RATE,YEAR,RADIUS
from adjudicate import raw_law,strain_tensor
from arcana_worldsim.r6.material_rheology_provider import evaluate_dislocation_creep

DELIVERY=REPO.parent/"ARCANA_R6_T0_R36_DELIVERY_NEW01"
R36=DELIVERY/"fair-fresh-restore/R6_T0_P1R36_20261218_NEW01"
SOURCES={
 "ASPECT":"https://aspect-documentation.readthedocs.io/en/v3.1.0/parameters/Material_20model.html",
 "wet_quartz":"https://doi.org/10.1029/2020JB021302",
 "dry_diffusion":"https://doi.org/10.1029/2006JB004586",
 "dry_GBS":"https://doi.org/10.1029/2011JB008220",
 "quartz_solution":"https://doi.org/10.1029/2008JB005652",
 "elastic":"https://rses.anu.edu.au/seismology/ak135/ak135t.html",
 "grain_size":"https://doi.org/10.1029/2017JB014847"
}
GRAINS=(.0001,.001,.01)


def baseline():
    pin=read(CODE.parent/"r6_t0_r36/receipt.json")
    actual=exact_inventory(R36)
    assert all(actual[k]==pin["archive"][k] for k in ("files","manifest_sha256","bytes"))
    assert sha(DELIVERY/"r36-fair.tar.zst")==pin["archive"]["archive_sha256"]
    assert pin["CANON_R_G_SCOPE"]=="PASS" and pin["T0_R_D"]=="CLOSED_1_OF_8"
    assert pin["replay"]["inherited_histories"]==44
    for name,digest in pin["reports"].items():
        assert sha(R36/(name+".json"))==digest
    return pin["archive"]


def elastic(row):
    # AK135 velocities, PRE density; explicit effective elastic analogue.
    if row["layer"]==1:
        vp,vs=(5800.,3460.) if row["depth_m"]<20000 else (6500.,3850.)
        rho=2800.
    else:
        vp,vs=(8040.,4480.) if row["depth_m"]<77500 else (8045.,4490.)
        rho=3300.
    G=rho*vs**2
    K=rho*(vp**2-4*vs**2/3)
    young=9*K*G/(3*K+G)
    nu=(3*K-2*G)/(2*(3*K+G))
    return G,K,young,nu


def olivine_rates(P,T,sigma,grain):
    # ASPECT uses second invariants. Convert differential (von Mises)
    # stress sigma to tau_II and epsilon_II to equivalent strain rate.
    tau=sigma/math.sqrt(3.)
    factor=2/math.sqrt(3.)
    diffusion=factor*1.5e-15*tau*grain**-3*math.exp(-(375000+P*6e-6)/(R*T))
    dislocation=factor*1.1e-16*tau**3.5*math.exp(-(530000+P*14e-6)/(R*T))
    # Hansen triaxial GBS law, differential stress MPa, grain micrometres.
    # Pressure dependence was not resolved by the cited calibration.
    gbs=10**4.8*(sigma/1e6)**2.9/(grain*1e6)**.7*math.exp(-445000/(R*T))
    return diffusion,dislocation,gbs


def quartz_rate(row,sigma,factor):
    # Retain exact R35 interpolation for diagnostic comparison, no phase
    # claim. Fugacity multiplier explores one decade on either side.
    P,T,pore=row["P_Pa"],row["T_K"],row["pore_Pa"]
    f=max(.5*pore,1e6)*factor/1e6
    s=sigma/1e6
    w=float(np.clip((P-560e6)/140e6,0,1))
    # Interpolate inverse-law coefficient and exponent, then invert.
    a=(1-w)/3.5+w/2
    logC=(1-w)*(math.log(1e6)+(math.log(RATE)+9.3*math.log(10)-.49*math.log(f)+(118000+P*2.59e-6)/(R*T))/3.5)
    logC+=w*(math.log(1e6)+(math.log(RATE)+7.9*math.log(10)-.49*math.log(f)+(77000+P*2.59e-6)/(R*T))/2)
    return 0. if sigma==0 else RATE*math.exp((math.log(sigma)-logC)/a)


def ranges(values):
    z=np.asarray(values,dtype=float)
    return [float(z.min()),float(z.max())]


def audit(work):
    base=baseline()
    packet=read(PARENT/"contract.json")
    m=Model(packet)
    raw=read(R36/"nonlinear.json")["cases"]["raw_positive_rate"]["R35_secant"]
    bounded=read(R36/"nonlinear.json")["cases"]["R35_bounded"]["R35_secant"]
    old=read(PARENT/"mechanical.json")["isostatic_stationary"]
    q=np.array(raw["all_velocity_increment_m_s"]).ravel()
    total=m.rigid+q
    cancellation=np.linalg.norm((total-m.rigid)-q)/np.linalg.norm(q)
    basal=-m.drag*total
    reconstructed=np.zeros(m.n)
    fields=[]
    for t,(dofs,B,area,mat,samples,gpe,eta) in m.elements.items():
        new=raw["elements"][str(t)]
        E=strain_tensor(B@q[dofs])
        rate=float(np.sqrt(2*np.sum(E*E)/3))
        result=np.zeros(3)
        for i,row in enumerate(samples):
            visc=new["depth_viscosity_Pa_s"][i]
            tensor=2*visc*E
            sigma=float(np.sqrt(1.5*np.sum(tensor*tensor)))
            result+=mat[3][i]*np.array([tensor[0,0]-tensor[2,2],tensor[1,1]-tensor[2,2],tensor[0,1]])
            exact,_,brittle=raw_law(row,rate)
            assert abs(sigma-exact)<=max(1e-12*exact,1e-25)
            G,K,young,nu=elastic(row)
            a=mat[1][i]
            fields.append([t,i,row["layer"],row["depth_m"],row["P_Pa"],row["T_K"],row["pore_Pa"],sigma,rate,visc,G,K,young,nu,float(brittle),a])
        reconstructed[dofs]+=area*B.T@result
    force_error=float(np.linalg.norm((reconstructed-basal-m.gpe)[m.free])/np.linalg.norm(m.rhs[m.free]))
    assert force_error<1e-10
    array=np.array(fields)
    np.savez_compressed(work/"fields.npz",fields=array,
        field_names=["triangle","sample","layer","depth_m","P_Pa","T_K","pore_Pa","sigma_eq_Pa","rate_eq_s","viscosity_Pa_s","G_Pa","K_Pa","E_Pa","nu","brittle","inverse_exponent"])
    rows=[]
    corrected_ratios=[]
    benchmark_ratios=[]
    for t,(dofs,B,area,mat,samples,gpe,eta) in m.elements.items():
        new=raw["elements"][str(t)]
        rate=new["rate_s_inverse"]
        for i,row in enumerate(samples):
            sigma=new["depth_stress_Pa"][i]
            if rate:
                corrected_rates=None
                if row["layer"]==2:
                    corrected_rates=olivine_rates(row["P_Pa"],row["T_K"],sigma,.001)
                    # Compare pure ASPECT dislocation inverse to R36 raw
                    # creep at equivalent rate (before any brittle cap).
                    _,creep,is_brittle=raw_law(row,rate)
                    provider=evaluate_dislocation_creep(temperature_k=row["T_K"],pressure_pa=row["P_Pa"],
                                                       strain_rate_s=math.sqrt(3)/2*rate)
                    native_sigma=math.sqrt(3)*2*provider["effective_shear_viscosity_pa_s"]*math.sqrt(3)/2*rate
                    benchmark_ratios.append(native_sigma/creep)
                    if not is_brittle:
                        corrected_ratios.append(corrected_rates[1]/rate)
            if row["layer"]==2:
                for grain in GRAINS:
                    r=olivine_rates(row["P_Pa"],row["T_K"],sigma,grain)
                    rows.append([t,i,row["layer"],grain,1.,*r,0.])
            else:
                for water in (.1,1.,10.):
                    rows.append([t,i,row["layer"],0.,water,0.,0.,0.,quartz_rate(row,sigma,water)])
    matrix=np.asarray(rows)
    np.savez_compressed(work/"mechanism_map.npz",values=matrix,
                        columns=["triangle","sample","layer","grain_m","fugacity_multiplier","diffusion_rate_eq","dislocation_rate_eq","GBS_rate_eq","quartz_rate_eq"])
    analysis={}
    for grain in GRAINS:
        sub=matrix[(matrix[:,2]==2)&(matrix[:,3]==grain)]
        floor=sub[:,5:8]
        positive=floor.sum(axis=1)>0
        counts=np.bincount(np.argmax(floor[positive],axis=1),minlength=3)
        analysis[str(grain)]={"dominant_counts_diffusion_dislocation_GBS":counts.tolist(),
                             "diffusion_rate_s_inverse":ranges(floor[:,0]),
                             "dislocation_rate_s_inverse":ranges(floor[:,1]),
                             "GBS_rate_s_inverse":ranges(floor[:,2])}
    relaxation={}
    for layer in (1,2):
        a=array[(array[:,2]==layer)&(array[:,8]>0)]
        eta,G=a[:,9],a[:,10]
        # Along active strain direction tangent viscosity eta*a; for cap
        # branch tangent zero, separate plastic classification.
        t=eta/G
        tangent=eta*a[:,15]/G
        tangent=tangent[a[:,14]==0]
        relaxation[str(layer)]={"G_Pa":ranges(G),"K_Pa":ranges(a[:,11]),"eta_over_G_years":ranges(t/YEAR),
                                 "positive_creep_tangent_eta_over_G_years":ranges(tangent/YEAR),
                                 "brittle_count":int(np.count_nonzero(a[:,14]))}
    oldrate=read(PARENT/"decision.json")["strain_rate_range_s_inverse"]
    low=read(R36/"adjudication.json")["independent_cases"]["raw_positive_rate"]["R35_secant"]["positive_rate_range_s_inverse"]
    co=np.linalg.norm(q.reshape(-1,2),axis=1).max()
    rigid=np.linalg.norm(m.rigid.reshape(-1,2),axis=1).max()
    # Characteristic ULP at planetary radius, and unit-coordinate equivalent.
    representation={"q_max_m_s":float(co),"rigid_max_m_s":float(rigid),"velocity_subtraction_relative_error":float(cancellation),
                    "one_year_increment_m":float(co*YEAR),"planetary_radius_ulp_m":float(np.spacing(RADIUS)),
                    "strain_max_one_year":low[1]*YEAR,"unit_coordinate_ulp":float(np.spacing(1.)),
                    "corotating_increment_required":True}
    return {"baseline":base,"R36_raw_force_relative":force_error,"R35_rate_interval":oldrate,"R36_raw_positive_rate_interval":low,
            "R35_to_R36_max_rate_ratio":oldrate[1]/low[1],
            "ASPECT_convention":{"sigma_eq_over_tau_II":math.sqrt(3),"rate_II_over_rate_eq":math.sqrt(3)/2,
             "inverse_stress_factor_provider_over_R36_dislocation":ranges(benchmark_ratios),
             "corrected_pure_dislocation_rate_over_R36_uncapped_rate":ranges(corrected_ratios),
             "adjudication":"R36 differential-stress and equivalent-strain invariants were internally consistent but used the ASPECT prefactor directly in that convention. The converted dry-olivine dislocation analogue differs; retained R36 solution remains exact for the declared original law."},
            "mantle_mechanism_maps":analysis,
            "quartz_water_sensitivity_rate_multiplier":[.1**.49,10**.49],
            "quartz_solution":"Need connected fluid-film and solubility/diffusivity/reaction kinetics. Applied water proxy alone does not determine it.",
            "GBS_scope":"Uncorrected lab triaxial comparator, unknown pressure dependence and microstructure; no production assignment.",
            "relaxation":relaxation,"resolution":representation,"sources":SOURCES,
            "physical_admission":False,"physical_dt_s":None}


if __name__=="__main__":
    path=Path(sys.argv[1])
    write(path/"regimes.json",audit(path))
