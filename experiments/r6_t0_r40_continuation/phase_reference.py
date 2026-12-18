"""Reclassify the active lithospheric mantle by a conservative thermal LAB.

The PRE temperature profile is retained. The original bulk mantle density
is identical to the compensation layer density, so changing the internal
material boundary preserves total mantle stock, geometry and GPE at T0.
"""
import json
from pathlib import Path
import shutil
import sys
import numpy as np
from global_initialization import SOURCE,PRE,G,RADIUS,read,sha
from spherical_inventory import volume,energy

def solidus(P):
    x=P/1e9
    return 1358.85+132.9*x-5.1*x*x

def temperature(coeff,f):
    return ((coeff[:,3]*f+coeff[:,2])*f+coeff[:,1])*f+coeff[:,0]

def main(parent,output):
    output.mkdir()
    (output/"spherical").mkdir();(output/"contact").mkdir()
    shutil.copyfile(parent/"contact/width_300000.npz",output/"contact/width_300000.npz")
    file=parent/"spherical/spherical_columns.npz"
    assert sha(file)==read(parent/"spherical/inventory.json")["state_sha256"]
    with np.load(file) as data:
        state={k:data[k] for k in data.files}
    z,a,b=(state[k] for k in ("roof_radius_m","moho_radius_m","lab_radius_m"))
    c=z-a;m=a-b
    rc,rm,ra,rw=(state[k] for k in ("crust_density_kg_m3","mantle_density_kg_m3","asthenosphere_density_kg_m3","water_density_kg_m3"))
    assert np.array_equal(rm,ra)
    pre=dict(zip(read(SOURCE/(PRE+".json"))["field_order"],np.loadtxt(SOURCE/(PRE+".dat"),skiprows=1).T,strict=True))
    coeff=np.stack([pre["layer2_"+f"c{k}_k"+("_m"+(str(k) if k>1 else "") if k else "")]*pre["mantle_lithosphere_thickness_m"]**k for k in range(4)],axis=1)
    def gap(f,margin):
        pressure=G*(rc*c+rm*m*f)
        return solidus(pressure)-temperature(coeff,f)-margin
    states={}
    for margin in (0.,50.,100.):
        # First loss of coherent subsolidus applicability, including
        # non-monotone geotherms. No deeper re-entry reattaches the material.
        lo=np.zeros(len(z));hi=np.ones(len(z));found=gap(lo,margin)<0
        hi[found]=0
        for f in np.linspace(0,1,257)[1:]:
            hit=(~found)&(gap(f,margin)<0)
            lo[hit]=f-1/256;hi[hit]=f;found|=hit
        for _ in range(48):
            mid=(lo+hi)/2
            valid=gap(mid,margin)>=0
            lo=np.where(valid,mid,lo);hi=np.where(valid,hi,mid)
        fraction=np.where(found,lo,1.)
        assert np.min(fraction)>0
        lab=a-m*fraction
        solid=state["solid_angle_sr"]
        transfer=float(np.sum(solid*rm*volume(b,lab)))
        Etransfer=float(np.sum(solid*energy(b,lab,rm,RADIUS-250000)))
        states[str(int(margin))]={"cut_nodes":int(np.count_nonzero(found)),
            "fraction_min":float(np.min(fraction)),"active_mantle_thickness_range_m":[float(np.min(a-lab)),float(np.max(a-lab))],
            "reclassified_mantle_mass_kg":transfer,"reclassified_gravitational_energy_J":Etransfer}
        if margin==50.:
            chosen=(fraction,lab)
    fraction,lab=chosen
    solid=state["solid_angle_sr"]
    oldm=float(np.sum(solid*rm*volume(b,a)));olda=float(np.sum(solid*ra*volume(RADIUS-250000,b)))
    newm=float(np.sum(solid*rm*volume(lab,a)));newa=float(np.sum(solid*ra*volume(RADIUS-250000,lab)))
    assert abs((newm+newa)/(oldm+olda)-1)<1e-12
    state["lab_radius_m"]=lab
    # Uniform mantle density means the total radial potential remains exact.
    state["thermal_mantle_fraction"]=fraction
    np.savez_compressed(output/"spherical/spherical_columns.npz",**state)
    report=read(parent/"spherical/inventory.json")
    report.update(scope="R40_CONSERVATIVE_PHASE_LIMITED_ACTIVE_LITHOSPHERE",state_sha256=sha(output/"spherical/spherical_columns.npz"),
        old_lithosphere_mantle_kg=oldm,old_asthenosphere_kg=olda,new_lithosphere_mantle_kg=newm,new_asthenosphere_kg=newa,
        total_mantle_stock_relative=abs((newm+newa)/(oldm+olda)-1),phase_margin_K=50.,physical_time_s=0.,
        transfer_scope="T0 material boundary reassignment; same bulk density, conserved total stock and potential, no temporal transition")
    (output/"spherical/inventory.json").write_text(json.dumps(report,indent=2)+"\n")
    (output/"phase_reference.json").write_text(json.dumps({"variants":states,"chosen_margin_K":50.,
        "original_R40_state_sha256":sha(file),"phase_state_sha256":report["state_sha256"],
        "phase_law":"Katz 2003 dry lherzolite reference; 50 K conservative margin as authorial model assumption",
        "solidus_source":"https://doi.org/10.1029/2002GC000433","mass_transfer_relative":report["total_mantle_stock_relative"],
        "material_role":"active solid lithosphere; warmer material assigned to external compensation/basal reservoir, not a local pure mineral claim"},indent=2)+"\n")
    print(json.dumps(states),flush=True)
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
