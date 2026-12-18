"""Diagnostic equilibrium prestress and bounded creep estimate for R37."""
from pathlib import Path
import math
import sys
import numpy as np
from regimes import CODE,REPO,R36,PARENT,Model,read,sha,write,elastic,olivine_rates,quartz_rate,GRAINS,R,YEAR


def plane_stress(row):
    G,K,_,_=elastic(row)
    lam=K-2*G/3
    L=2*G*lam/(lam+2*G)
    return np.array([[2*G+L,L,0],[L,2*G+L,0],[0,0,G]])


def deviatoric(stress):
    x,y,g=stress
    tensor=np.array([[x,g,0],[g,y,0],[0,0,0.]])
    return tensor-np.trace(tensor)/3*np.eye(3)


def equivalent(stress):
    s=deviatoric(stress)
    return float(np.sqrt(1.5*np.sum(s*s)))


def bound_rates(row,sigma):
    # Marginal source parameter envelopes; not a confidence interval.
    P,T=row["P_Pa"],row["T_K"]
    nominal_grain=.001
    if row["layer"]==2:
        diff,dis,gbs=olivine_rates(P,T,sigma,nominal_grain)
        # Diffusion: HK03 A, E=375±50kJ/mol, V=2..10 cm3/mol.
        # GBS: Hansen marginal extrema, unadjusted for P.
        tau=sigma/math.sqrt(3)
        upper_diff=(2/math.sqrt(3))*1.5e-15*tau*min(GRAINS)**-3*math.exp(-(325000+P*2e-6)/(R*T))
        upper_dis=(2/math.sqrt(3))*1.1e-16*tau**3.5*math.exp(-(480000+P*10e-6)/(R*T))
        # Stress exponent sensitivity must use explicit MPa convention.
        upper_gbs=max(10**5.6*(sigma/1e6)**n/(min(GRAINS)*1e6)**m*math.exp(-425000/(R*T))
                      for n in (2.6,3.2) for m in (.6,.8))
        return diff+dis+gbs,upper_diff+upper_dis+upper_gbs,{"diffusion":diff,"dislocation":dis,"GBS_comparator":gbs}
    dis=quartz_rate(row,sigma,1.)
    # Rutter/Brodie grain-sensitive wet volume diffusion, d in microns.
    diff=.4*(sigma/1e6)*math.exp(-220000/(R*T))/(nominal_grain*1e6)**2
    upper_diff=.4*(sigma/1e6)*math.exp(-165000/(R*T))/(min(GRAINS)*1e6)**2
    # Bound using both quartz branches over the R35 P,T domain and
    # marginal uncertainty; no assignment of a specific transition.
    pore=row["pore_Pa"]
    f=max(.5*pore,1e6)*10/1e6
    upper_dis=max(10**a*f**r*(sigma/1e6)**n*math.exp(-(Q+P*V)/(R*T))
                  for a,Q,n,da,dq,dn in ((-9.3,118000,3.5,.66,5000,.2),(-7.9,77000,2.,.34,8000,.1))
                  for a in (a-da,a+da) for Q in (Q-dq,Q+dq) for n in (n-dn,n+dn)
                  for V in (.14e-6,5.04e-6) for r in (.36,.62))
    return dis+diff,upper_dis+upper_diff,{"quartz_dislocation":dis,"quartz_diffusion":diff}


def prepare(model):
    K=np.zeros((model.n,model.n))
    for t,(dofs,B,area,mat,rows,gpe,eta) in model.elements.items():
        C=sum((w*plane_stress(row) for row,w in zip(rows,mat[3],strict=True)),np.zeros((3,3)))
        K[np.ix_(dofs,dofs)]+=area*B.T@C@B
    # Solve displacement-equivalent prestress on fixed reference geometry.
    # This is an elastic diagnostic, not evolutionary integration.
    u=np.zeros(model.n)
    u[model.free]=np.linalg.solve(K[np.ix_(model.free,model.free)],model.rhs[model.free])
    reaction=K@u-model.rhs
    error=np.linalg.norm(reaction[model.free])/np.linalg.norm(model.rhs[model.free])
    assert error<1e-10
    records={}
    aggregate={}
    for t,(dofs,B,area,mat,rows,gpe,eta) in model.elements.items():
        strain=B@u[dofs]
        stress=np.array([plane_stress(row)@strain for row in rows])
        records[str(t)]={"reference_elastic_strain":strain.tolist(),"stress_plane_Pa":stress.tolist()}
        for s,row in zip(stress,rows,strict=True):
            sigma=equivalent(s)
            if sigma==0: continue
            nominal,upper,branches=bound_rates(row,sigma)
            G,bulk,_,_=elastic(row)
            cap=row["friction_differential_Pa"]
            aggregate.setdefault(row["layer"],[]).append((sigma,cap,nominal,upper,sigma/(3*G*upper),G,bulk))
    summaries={}
    for layer,values in aggregate.items():
        a=np.array(values)
        summaries[str(layer)]={"stress_eq_Pa":[float(a[:,0].min()),float(a[:,0].max())],
            "max_stress_over_R35_coulomb":float(np.max(a[:,0]/a[:,1])),
            "nominal_creep_rate_max_s_inverse":float(a[:,2].max()),"upper_creep_rate_max_s_inverse":float(a[:,3].max()),
            "lower_effective_relaxation_s":float(a[:,4].min()),
            "lower_tangent_relaxation_s":float(a[:,4].min()/4),
            "G_Pa":[float(a[:,5].min()),float(a[:,5].max())],"K_Pa":[float(a[:,6].min()),float(a[:,6].max())]}
    # Domain crossing with the slowest reference shear speed.
    separation=np.linalg.norm(model.xy[:,None,:]-model.xy[None,:,:],axis=2).max()
    crossing=float(separation/3460.)
    horizon=min(v["lower_tangent_relaxation_s"] for v in summaries.values())*.01
    return {"scope":"conditional elastic prestress and short-horizon regime screen, not T0",
            "model":"plane-stress small-strain elastic perturbation about hydrostatic PRE, stationary-mantle basal traction at Euler velocity",
            "initial_displacement_equivalent_m":u.tolist(),"reaction_N":reaction.tolist(),"initial_mechanical_relative":float(error),
            "depth_stresses":records,"layer_bounds":summaries,
            "elastic_crossing_time_s":crossing,"short_horizon_upper_s":horizon,"ratio_horizon_to_crossing":horizon/crossing,
            "assumptions":{"grain_m_range":[.0001,.01],"nominal_grain_m":.001,
                "moduli":"AK135 reference velocities with PRE density; isotropic plane stress increments",
                "fluid_films":"pressure-solution contribution unknown; envelope excludes mobile connected fluid films and requires explicit model assumption",
                "prestress":"initial incremental elastic equilibrium with nonzero stress, FEG isostatic reference geometry held fixed",
                "R35_forcing":"same SOURCE Euler outer cut, same stationary mantle reference, same one GPE owner",
                "uncertainty":"separate marginal parameter extrema, no calibrated posterior"},
            "sources":["https://doi.org/10.1029/2011JB008220","https://research.manchester.ac.uk/en/publications/experimental-grain-size-sensitive-flow-of-hot-pressed-brazilian-q/",
                       "https://aspect-documentation.readthedocs.io/en/v3.1.0/parameters/Material_20model.html"],
            "physical_T0_admitted":False,"physical_dt_s":None}


if __name__=="__main__":
    p=Path(sys.argv[1])
    write(p/"elastic_diagnostic.json",prepare(Model(read(PARENT/"contract.json"))))
