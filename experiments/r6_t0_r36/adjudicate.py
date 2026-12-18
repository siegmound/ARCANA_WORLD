"""Independent R36 constitutive, physical-domain and conservation audit."""
from pathlib import Path
import math
import sys
import numpy as np
from nonlinear import PARENT,CODE,REPO,read,sha,write,Model,R,RATE,FLOOR,LIMITS,MODES,STARTS


def raw_law(row,rate):
    if rate==0:
        return 0.,0.,False
    P,T,pore=row["P_Pa"],row["T_K"],row["pore_Pa"]
    if row["layer"]==1:
        f=max(.5*pore,1e6)/1e6
        low=((rate/10**(-9.30)/f**.49)*math.exp((118000+P*2.59e-6)/(R*T)))**(1/3.5)*1e6
        high=((rate/10**(-7.90)/f**.49)*math.exp((77000+P*2.59e-6)/(R*T)))**.5*1e6
        w=max(0.,min(1.,(P-560e6)/140e6))
        creep=low**(1-w)*high**w
    else:
        creep=(rate/1.1e-16*math.exp((530000+P*14e-6)/(R*T)))**(1/3.5)
    cap=row["friction_differential_Pa"]
    return min(creep,cap),creep,cap<creep


def strain_tensor(e):
    x,y,g=e
    return np.array([[x,g/2,0],[g/2,y,0],[0,0,-x-y]])


def ratio_range(x):
    x=tuple(x)
    return [float(min(x)),float(max(x))]


def attribution(model,old):
    q=np.array(old["all_velocity_increment_m_s"]).ravel()
    rows=[]
    for t,(dofs,B,area,mat,samples,gpe,eta) in model.elements.items():
        strain=B@q[dofs]
        E=strain_tensor(strain)
        rate=float(np.sqrt(2*np.sum(E*E)/3))
        if not rate: continue
        for row in samples:
            raw,creep,brittle=raw_law(row,rate)
            ref,_,_=raw_law(row,RATE)
            secant_unbounded=ref*rate/RATE
            used=row["eta_Pa_s"]*3*rate
            rows.append((t,row["layer"],rate,used/raw,secant_unbounded/raw,brittle,row["regularized"]))
    center=[v for v in rows if v[0] in model.packet["central_triangles"]]
    report={"positive_rate_samples":len(rows),"central_rate_s_inverse":ratio_range(v[2] for v in center),
            "central_R35_stress_over_raw":ratio_range(v[3] for v in center),
            "central_reference_secant_without_clipping_over_raw":ratio_range(v[4] for v in center),
            "central_brittle_samples":sum(v[5] for v in center),"central_reference_clip_samples":sum(v[6] for v in center),
            "central_5pct_failed_samples":sum(abs(v[3]-1)>.05 for v in center),
            "central_samples":len(center),
            "attribution":"R35 uses a frozen reference secant and clipping. No common exponent is used by this membrane; the two quartz exponents and olivine are separate. Tensor invariant at incompressible plane strain is consistent with sigma=3 eta effective_rate. Native linear residual passed, so nonlinear iteration was absent, not a failed iteration.",
            "physical_domain_independent_gate":"Phase, water and creep validity remain separate."}
    return report


def independent(model,case,mode):
    q=np.array(case["all_velocity_increment_m_s"]).ravel()
    internal=np.zeros(model.n)
    diss=0.;errors=[];eta_values=[];rates=[];stresses=[];counts={"zero_rate":0,"positive_rate":0,"below_floor_positive":0,"clip_upper":0,"clip_lower":0,"brittle":0,"failed_5pct":0}
    dominance={}
    for t,(dofs,B,area,mat,rows,gpe,old_eta) in model.elements.items():
        output=case["elements"][str(t)]
        e=B@q[dofs]
        E=strain_tensor(e)
        rate=float(np.sqrt(2*np.sum(E*E)/3))
        assert np.allclose(e,output["strain"],rtol=1e-13,atol=1e-40)
        assert abs(rate-output["rate_s_inverse"])<=max(rate*1e-12,1e-40)
        stress_sum=np.zeros(3)
        layer_power={}
        for i,(row,eta,w) in enumerate(zip(rows,output["depth_viscosity_Pa_s"],mat[3],strict=True)):
            tensor=2*eta*E
            # Plane stress-resultant for the 3D zero-divergence constraint.
            reduced=np.array([tensor[0,0]-tensor[2,2],tensor[1,1]-tensor[2,2],tensor[0,1]])
            stress_sum+=w*reduced
            actual=float(np.sqrt(1.5*np.sum(tensor*tensor)))
            raw,creep,brittle=raw_law(row,rate)
            counts["brittle"]+=brittle
            counts["clip_upper"]+=int(mode=="R35_bounded" and eta==LIMITS[1])
            counts["clip_lower"]+=int(mode=="R35_bounded" and eta==LIMITS[0])
            if rate:
                err=abs(actual-raw)/raw
                errors.append(err);rates.append(rate);stresses.append(actual)
                counts["positive_rate"]+=1
                counts["below_floor_positive"]+=rate<FLOOR
                counts["failed_5pct"]+=err>.05
            else:
                assert actual==0 and raw==0
                counts["zero_rate"]+=1
            assert np.isclose(actual,output["depth_stress_Pa"][i],rtol=1e-12,atol=1e-30)
            power=float(area*w*np.sum(tensor*E))
            layer_power[row["layer"]]=layer_power.get(row["layer"],0.)+power
            eta_values.append(eta)
        assert np.allclose(stress_sum,output["stress_resultant_N_m"],rtol=1e-12,atol=1e-16)
        internal[dofs]+=area*B.T@stress_sum
        diss+=area*e@stress_sum
        dominance[str(t)]={"crust_power_W":layer_power[1],"mantle_power_W":layer_power[2]}
    basal=-model.drag*(q+model.rigid)
    reaction=np.array(case["outer_reaction_N"]).ravel()
    residual=internal-basal-model.gpe-reaction
    force=model.gpe+basal+reaction
    scale=max(np.linalg.norm(model.rhs[model.free]),1.)
    fscale=max(sum(np.linalg.norm(f.reshape(-1,2),axis=1).sum() for f in (model.gpe,basal,reaction)),1.)
    torque=float(np.sum(model.xy[:,0]*force.reshape(-1,2)[:,1]-model.xy[:,1]*force.reshape(-1,2)[:,0]))
    work=float(q@force-diss)
    wscale=max(abs(q@model.gpe)+abs(q@basal)+abs(q@reaction)+abs(diss),1.)
    result={"independent_mechanical_relative":float(np.linalg.norm(residual[model.free])/scale),
            "independent_force_relative":float(np.linalg.norm(force.reshape(-1,2).sum(axis=0))/fscale),
            "independent_torque_relative":abs(torque)/(fscale*np.max(np.linalg.norm(model.xy,axis=1))),
            "independent_work_relative":abs(work)/wscale,"independent_dissipation_W":float(diss),
            "raw_constitutive_error_positive_max":max(errors),"all_zero_rates_exact_pass":True,
            "raw_5_percent_gate":max(errors)<=.05,"counts":counts,"positive_rate_range_s_inverse":ratio_range(rates),
            "stress_range_Pa":ratio_range(stresses),"effective_viscosity_range_Pa_s":ratio_range(eta_values),
            "layer_dissipation":dominance,"initial_guess_parity_relative":case["initial_guess_parity_relative"]}
    assert diss>=0 and min(eta_values)>0
    return result


def domain(model,results):
    from r34_physical import ROOT
    evidence=ROOT/"R6_THERMO_C06_REGIONAL_MATERIAL_HYPOTHESIS_NEW01/GEOLOGICAL_SOURCE_AUTHORITY.json"
    lib=ROOT/"R6_THERMO_M04_EXACT_MATERIAL_LIBRARY_NEW01/LIBRARY.json"
    c06=read(evidence)
    m04=read(lib)
    assert c06["physical_material_assignments"]==0 and not m04["interpolation_authorized"]
    rows=next(iter(model.packet["columns"].values()))
    groups={}
    for name in sorted(set(x["regime"] for x in rows)):
        relevant=[x for x in rows if x["regime"]==name]
        groups[name]={"thickness_m":sum(x["dz_m"] for x in relevant),"P_Pa":ratio_range(x["P_Pa"] for x in relevant),
                      "T_K":ratio_range(x["T_K"] for x in relevant)}
    # R35 actual compact physical domains. The pressure-bin gap is an
    # empirical support gap, not a phase boundary or a calibrated blend.
    return {"source_C06_sha256":sha(evidence),"source_M04_sha256":sha(lib),"physical_assignments":0,
            "interpolation_allowed":False,"columns":groups,
            "observed_rate_bounds_by_mode":{mode:results[mode]["R35_secant"]["positive_rate_range_s_inverse"] for mode in MODES},
            "quartz":{"source":"https://doi.org/10.1029/2020JB021302","low_pressure_natural_P_Pa":[240e6,560e6],
                      "high_pressure_lab_P_Pa":[700e6,1600e6],"gap_P_Pa":[560e6,700e6],
                      "high_pressure_extrapolation":"study reports up to three orders strain-rate bias already at 1e-15–1e-11 s^-1",
                      "R35_fugacity_proxy":"0.5 hydrostatic pore pressure; no calibrated water activity on ARCANA support","phase_status":"unqualified"},
            "olivine":{"source":"https://doi.org/10.1029/2018JB015853","activation_volume_cm3_mol":[10,20],
                       "specific_test_T_K":1373,"specific_test_P_Pa":[1.8e9,8.8e9],"test_rate_s_inverse":1e-5,
                       "R35_P_at_1373K_Pa":1.502082937e9,"phase_status":"unqualified",
                       "observed_rate_outside_direct_calibration":True},
            "status":"FAIL_SOURCE_BACKED_CONSTITUTIVE_DOMAIN",
            "smallest_resolution":"Calibrate an effective cold crust and transition law using matched P–T–rate–stress and hydration/fugacity, and identify an olivine-bearing aggregate mechanism on the actual low-rate mantle support. Supply phase/aggregate and grain-scale applicability. Then rerun the same ratified forcing; no new model-selection approval is needed if supported."}


def audit(work):
    packet=read(PARENT/"contract.json")
    model=Model(packet)
    raw=read(work/"nonlinear.json")
    checks={mode:{start:independent(model,raw["cases"][mode][start],mode) for start in STARTS} for mode in MODES}
    for mode,cases in checks.items():
        for start,row in cases.items():
            assert max(row["independent_mechanical_relative"],row["independent_force_relative"],row["independent_torque_relative"],row["independent_work_relative"])<=1e-10
            assert row["initial_guess_parity_relative"]<=1e-6
    support=domain(model,checks)
    old=read(PARENT/"mechanical.json")["isostatic_stationary"]
    return {"attribution":attribution(model,old),"independent_cases":checks,"domain":support,
            "zero_rate_adjudication":"Original in-loop raw metric compares zero-rate stress to nonzero stress evaluated at the numerical rate floor. At exactly zero rate the continuous raw law and computed stress are both zero. Independent final gate handles those samples exactly and retains the original metric.",
            "status":"BLOCKED_PHYSICAL_SOURCE_DOMAIN_AFTER_NONLINEAR_QUALIFICATION","physical_T0_admitted":False,
            "physical_dt_s":None,"physical_T1":None,"physical_T2":None,"physical_invocations":0,
            "CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","M01":0,"WORLD_HISTORY_advances":0}


if __name__=="__main__":
    write(Path(sys.argv[2]),audit(Path(sys.argv[1])))
