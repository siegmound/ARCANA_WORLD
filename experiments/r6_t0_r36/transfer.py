"""Read-only central patch transfer and geometry/mass consistency witness."""
from pathlib import Path
import math
import sys
import numpy as np
from nonlinear import CODE,PARENT,Model,read,sha,write,pre_for_nodes,column_hydrostatics,G,RADIUS,YEAR,MODES
from experiments.plate58_deforming_explore_v1.spherical_exterior import spherical_triangle_area
from material_step import PatchState,measure,safe_geometry_time


def audit(work):
    packet=read(PARENT/"contract.json")
    old=read(PARENT/"decision.json")
    model=Model(packet)
    snapshot=PatchState.from_snapshot(old["regional_state_candidate"])
    inventory=measure(snapshot)
    ids=model.ids
    chosen=tuple(int(n) for n in snapshot.node_ids)
    loc=[ids.index(n) for n in chosen]
    pre=pre_for_nodes(set(ids))
    area=np.zeros(len(ids))
    for nodes in packet["triangles"].values():
        ix=[ids.index(n) for n in nodes]
        a=spherical_triangle_area(model.radial[ix],RADIUS)
        area[ix]+=a/3
    mass={}
    for name in ("feg_elevation_m","isostatic_elevation_m"):
        p=[column_hydrostatics(pre[n],h,gravity_m_s2=G,reference_elevation_m=-200000.)["hydrostatic_normal_pressure_Pa"]
           for n,h in zip(ids,packet[name])]
        mass[name]={"reference_column_mass_kg":float(area@np.array(p)/G),"pressure_span_Pa":float(np.ptp(p))}
    difference=(mass["isostatic_elevation_m"]["reference_column_mass_kg"]-mass["feg_elevation_m"]["reference_column_mass_kg"])
    cases=read(work/"nonlinear.json")["cases"]
    output={}
    for mode in MODES:
        case=cases[mode]["R35_secant"]
        q=np.array(case["all_velocity_increment_m_s"]).ravel()
        basal=-model.drag*(q+model.rigid)
        central=np.zeros(model.n)
        for t in packet["central_triangles"]:
            dofs,B,a,mat,rows,gpe,eta=model.elements[t]
            stress=np.array(case["elements"][str(t)]["stress_resultant_N_m"])
            central[dofs]+=a*B.T@stress-gpe-basal[dofs]*(a/3)/np.repeat(model.mass[dofs[::2]//2],2)
        check=np.array(case["central_cut_reaction_N"])
        assert np.array_equal(np.array(case["central_nodes"]),np.array(chosen))
        assert np.allclose(central.reshape(-1,2)[loc],check,rtol=1e-12,atol=1e-6)
        delta=q.reshape(-1,2)@model.basis
        delta-=model.radial*np.sum(delta*model.radial,axis=1)[:,None]
        velocity=(model.rigid3+delta)[loc]
        assert np.max(abs(np.einsum("ij,ij->i",velocity,model.radial[loc])))<1e-20
        geometry_limit=safe_geometry_time(snapshot,2*np.linalg.norm(velocity,axis=1),1e-8)
        output[mode]={"central_node_ids":list(chosen),"central_cut_reaction_N":check.tolist(),
                      "central_material_velocity_xyz_m_s":velocity.tolist(),"central_corotating_velocity_xyz_m_s":delta[loc].tolist(),
                      "central_increment_norm_max_m_s":float(np.max(np.linalg.norm(delta[loc],axis=1))),
                      "geometry_limit_s":geometry_limit,"conditional_forcing_expiry_s":YEAR,
                      "physical_dt_s":None,"physical_admission":False}
    return {"R35_snapshot_sha256":sha(PARENT/"decision.json"),"R33_operator_sha256":sha(CODE.parent/"r6_t0_r33/material_step.py"),
            "regional_numerical_state":snapshot.snapshot(),"area_m2":inventory["area_m2"].tolist(),"volume_m3":inventory["volume_m3"].tolist(),
            "reference_geometry_mass":mass,"column_mass_difference_kg":difference,
            "column_mass_relative_difference":difference/mass["feg_elevation_m"]["reference_column_mass_kg"],
            "scope":"Reference column mass comparison with FEG numerical support. Isostatic initialization is a model geometry, not an accepted mass-conserving remap of a physical FEG state.",
            "transfers":output,"physical_dt_s":None,"physical_T1":None,"physical_T2":None}


if __name__=="__main__":
    write(Path(sys.argv[2]),audit(Path(sys.argv[1])))
