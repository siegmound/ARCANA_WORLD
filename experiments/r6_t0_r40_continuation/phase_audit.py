"""Initial thermal-LAB stock reclassification audit on authentic PRE columns."""
from pathlib import Path
import json
import sys
import numpy as np
from global_initialization import SOURCE,PRE,G,RADIUS,read
from phase_reference import temperature,solidus
from spherical_inventory import volume,energy

def main(original,phase,output):
    with np.load(original/"spherical/spherical_columns.npz") as f:raw={k:f[k] for k in f.files}
    with np.load(phase/"spherical/spherical_columns.npz") as f:new={k:f[k] for k in f.files}
    for key in ("roof_radius_m","moho_radius_m","sea_radius_m","solid_angle_sr","crust_density_kg_m3","mantle_density_kg_m3","column_potential_energy_J_sr","basal_pressure_Pa"):assert np.array_equal(raw[key],new[key])
    z,a,b=(raw[k] for k in ("roof_radius_m","moho_radius_m","lab_radius_m"))
    fraction=new["thermal_mantle_fraction"];m=a-b;c=z-a
    rc,rm=raw["crust_density_kg_m3"],raw["mantle_density_kg_m3"];omega=raw["solid_angle_sr"]
    pre=dict(zip(read(SOURCE/(PRE+".json"))["field_order"],np.loadtxt(SOURCE/(PRE+".dat"),skiprows=1).T,strict=True))
    coeff=np.stack([pre["layer2_"+f"c{k}_k"+("_m"+(str(k) if k>1 else "") if k else "")]*pre["mantle_lithosphere_thickness_m"]**k for k in range(4)],axis=1)
    q,w=np.polynomial.legendre.leggauss(32);q=(q+1)/2;w=w/2
    def integrate(lo,hi):
        E=0.;mass=0.;maxT=0.;mingap=1e20
        for t,wt in zip(q,w,strict=True):
            f=lo+(hi-lo)*t
            T=temperature(coeff,f)
            weight=omega*rm*(a-m*f)**2*m*(hi-lo)*wt
            E+=np.sum(weight*1000*T)
            mass+=weight.sum()
            P=G*(rc*c+rm*m*f)
            mingap=min(mingap,float(np.min((solidus(P)-T)[hi>lo],initial=1e10)))
            maxT=max(maxT,float(np.max(T[hi>lo],initial=0)))
        return float(E),float(mass),mingap,maxT
    whole=integrate(np.zeros_like(fraction),np.ones_like(fraction))
    coherent=integrate(np.zeros_like(fraction),fraction)
    receiver=integrate(fraction,np.ones_like(fraction))
    residual=abs((coherent[0]+receiver[0])/whole[0]-1)
    assert residual<1e-12
    assert coherent[2]>49.9
    radius=new["lab_radius_m"]
    transfer=float(np.sum(omega*rm*volume(b,radius)))
    assert abs(receiver[1]/transfer-1)<1e-12
    report={"scope":"T0 sensible thermal inventory in effective Cp=1000 J/kg/K reference model",
        "original_mantle_sensible_J":whole[0],"active_mantle_sensible_J":coherent[0],"external_reassigned_sensible_J":receiver[0],
        "sensible_heat_partition_relative":residual,"reassigned_mass_kg":receiver[1],
        "minimum_original_dry_solidus_margin_K":whole[2],"minimum_active_dry_solidus_margin_K":coherent[2],
        "maximum_temperature_original_K":whole[3],"maximum_temperature_active_K":coherent[3],
        "latent_heat_scope":"Transferred material remains in the external mechanical/compensation reservoir. Its detailed melt fraction and separate latent heat are unqualified; no melt production or transport attributed to the active coherent lithosphere.",
        "GPE_source_state_identical":True}
    output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report),flush=True)
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
