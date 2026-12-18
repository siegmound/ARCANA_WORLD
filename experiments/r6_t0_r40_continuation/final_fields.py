"""Read back physical field ranges on the final accepted global checkpoint."""
from pathlib import Path
import json
import sys
import numpy as np
from campaign import read,restore,MODES
from secular import Secular,YEAR,vm
from global_initialization import RADIUS

def main(work,out):
    root=work/"physical_campaign"
    r=read(root/"result.json") if (root/"result.json").exists() else read(root/"progress.json")
    first=r["checkpoints"][0];last=r["checkpoints"][-1]
    model=Secular(work/"phase_reference",work/"prestress_volume16")
    def bounds(a):return [float(np.min(a)),float(np.max(a))]
    initial=restore(root/"payloads"/first["payloads"]["nominal"]["file"],first["payloads"]["nominal"]["sha256"])
    data={}
    for mode,factor in MODES.items():
        ref=last["payloads"][mode]
        state=restore(root/"payloads"/ref["file"],ref["sha256"])
        geo=state["geo"];z,a,b=(geo[k] for k in ("z","a","b"))
        t=state["heat"]/model.capacity
        pressure=[float("inf"),0.];temp=[float("inf"),0.];eta=[float("inf"),0.];maxstress=0.;yieldratio=0.
        for i,sample in enumerate(model.samples):
            C,cap,w,T,P,margin,V=model.coefficients(sample,geo,t,factor);valid=w>0
            pressure=[min(pressure[0],float(P[valid].min())),max(pressure[1],float(P[valid].max()))]
            temp=[min(temp[0],float(T[valid].min())),max(temp[1],float(T[valid].max()))]
            viscosity=1/V[:,2]
            eta=[min(eta[0],float(viscosity[valid].min())),max(eta[1],float(viscosity[valid].max()))]
            stress=vm(state["stress"][i]);maxstress=max(maxstress,float(stress[valid].max()))
            yieldratio=max(yieldratio,float(np.max(stress[valid]/cap[valid])))
        traction=np.linalg.norm(state["basal"].reshape(-1,2),axis=1)/model.m.nodal_area
        data[mode]={"displacement_m":bounds(np.linalg.norm(state["u"].reshape(-1,2),axis=1)),
            "last_velocity_m_year":bounds(np.linalg.norm(state["v"].reshape(-1,2),axis=1)*YEAR),
            "crust_thickness_change_m":bounds((z-a)-(initial["geo"]["z"]-initial["geo"]["a"])),
            "mantle_thickness_change_m":bounds((a-b)-(initial["geo"]["a"]-initial["geo"]["b"])),
            "sea_level_change_m":float(geo["sea"]-initial["geo"]["sea"]),
            "normal_pressure_change_Pa":float(geo["pressure"]-initial["geo"]["pressure"]),
            "P_Pa":pressure,"T_K":temp,"effective_viscosity_Pa_s":eta,
            "max_von_Mises_Pa":maxstress,"endpoint_yield_ratio":yieldratio,
            "basal_traction_Pa":bounds(traction),"temperature_anomaly_K":bounds(t),
            "solid_angle_relative":float(abs(np.sum(geo["face"])/(4*np.pi)-1))}
    report={"clock_s":last["clock_s"],"checkpoint":last["checkpoint"],"fields":data,
        "elastic_crossing_time_s":2*np.pi*RADIUS/3460,
        "minimum_basal_Maxwell_time_s":1e19/3/(3300*4480.**2),
        "squared_crossing_to_relaxation":float((2*np.pi*RADIUS/3460/(1e19/3/(3300*4480.**2)))**2)}
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
