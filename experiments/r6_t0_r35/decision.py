"""Form a numerical decision packet from the observed conditional mechanics."""
from pathlib import Path
import math
import sys
import numpy as np
from initialize import CODE, PARENT, REPO, read, sha, write, YEAR, G,RADIUS,quartz,pre_for_nodes
from initialize import frames_and_cartesian
from material_step import PatchState, measure, safe_geometry_time
from verify_r33 import history


def decision(work):
    contract=read(work/"contract.json")
    results=read(work/"mechanical.json")
    name="isostatic_stationary"
    row=results[name]
    ids=contract["nodes"]
    index={n:i for i,n in enumerate(ids)}
    cell_ids=contract["central_triangles"]
    chosen=sorted({n for t in cell_ids for n in contract["triangles"][str(t)]})
    loc={n:i for i,n in enumerate(chosen)}
    triangles=[[loc[n] for n in contract["triangles"][str(t)]] for t in cell_ids]
    ll=np.array(contract["canonical_lat_lon"])
    xyz,radial,east,north=frames_and_cartesian(ll,RADIUS)
    ix=[index[n] for n in chosen]
    _,_,ec,nc=frames_and_cartesian([ll.mean(axis=0)],RADIUS)
    dq=np.array(row["all_velocity_increment_m_s"])@np.vstack((ec,nc))
    dq-=radial*np.sum(dq*radial,axis=1)[:,None]
    u=np.cross(contract["euler_rad_per_year"],xyz)/YEAR+dq
    raw=pre_for_nodes(set(chosen))
    mass=[];rho=[];cp=[];temps=[];roof=[]
    # Construct constant sector states from the approved numerical PRE model.
    for tri in triangles:
        ns=[chosen[i] for i in tri]
        h=RADIUS+np.mean([contract["isostatic_elevation_m"][index[n]] for n in ns])
        roof.append(float(h))
        rr=[];cc=[];tt=[];mm=[]
        v=radial[ix][tri]
        if np.linalg.det(v)<0:
            tri[1],tri[2]=tri[2],tri[1]
            v=radial[ix][tri]
        angle=2*math.atan2(np.linalg.det(v),1+v[0]@v[1]+v[1]@v[2]+v[2]@v[0])
        for layer,key in ((1,"crust"),(2,"mantle")):
            p=raw[ns[0]]
            z0=p[f"layer{layer}_z0_m"];z1=p[f"layer{layer}_z1_m"]
            d=p[f"{key}_density_kg_m3"]
            volume=angle*((h-z0)**3-(h-z1)**3)/3
            rr.append(d);cc.append(p[f"{key}_cp_j_kg_k"]);mm.append(volume*d)
            records=[x for x in contract["columns"][str(ns[0])] if x["layer"]==layer]
            tt.append(float(np.average([x["T_K"] for x in records],weights=[(h-x["depth_m"])**2 for x in records])))
        rho.append(rr);cp.append(cc);temps.append(tt);mass.append(mm)
    state=PatchState.from_snapshot(dict(clock_s=0.,vertices=radial[ix].tolist(),triangles=triangles,node_ids=list(map(str,chosen)),
         element_ids=list(map(str,cell_ids)),reference_radius_m=RADIUS,surface_radius_m=roof,
         material_ids=[["wet_quartz_effective_conditional","dry_olivine_effective_conditional"]]*len(triangles),
         mass_kg=mass,density_kg_m3=rho,heat_capacity_J_kg_K=cp,temperature_K=temps,cumulative_energy_J=[0.]*7))
    m=measure(state)
    speed=np.linalg.norm(u[ix],axis=1)
    geometry=safe_geometry_time(state,2*speed,1e-8)
    strains=np.array(row["central_engineering_strain_s_inverse"])
    # Equivalent rate for zero volumetric strain 3D closure.
    ex,ey,gamma=strains.T
    eq=np.sqrt((2/3)*(ex**2+ey**2+(ex+ey)**2+gamma**2/2))
    bounds=[float(eq.min()),float(eq.max())]
    # The linearized membrane is evaluated far from the reference secant
    # rate. Report that distance explicitly; no physical timestep admitted.
    transitions={}
    for n in chosen:
        data=contract["columns"][str(n)]
        transitions[str(n)]={k:sum(x["dz_m"] for x in data if x["regime"]==k) for k in ("low","uncalibrated_transition","high")}
    return {"selected_model":name,"contract_sha256":sha(work/"contract.json"),"mechanical_sha256":sha(work/"mechanical.json"),
            "regional_state_candidate":state.snapshot(),"geometry_area_m2":m["area_m2"].tolist(),"volume_m3":m["volume_m3"].tolist(),
            "material_velocity_xyz_m_s":u[ix].tolist(),"strain_rate_range_s_inverse":bounds,
            "linearization_rate_s_inverse":contract["assumptions"]["constitutive_reference_rate_s"],
            "quartz_pressure_domain_thickness_m":transitions,"geometry_limit_s":geometry,
            "proposed_forcing_expiry_s":YEAR,"historical_authorization_ceiling_s":10*YEAR,
            "physical_dt_s":None,"physical_T1":None,"physical_invocations":0,
            "acceptance":{"constitutive_secant_error_relative":0.05,"step_halving_geometry_relative":1e-6,
                          "mass_relative":1e-12,"energy_work_relative":1e-8,"determinant_floor":1e-8},
            "remaining_decision":"Ratify isostatic support, stationary mantle and mineral load-bearing assumptions as a model. Reassemble a nonlinear per-layer law with calibrated wet fugacity and cold/transition closure, verify phase range and actual strain-rate residual before physical authorization. Do not select a timestep until contact, constitutive validity and truncation limits are established.",
            "scope":"Populated numerical initial state, conditional mechanical results. No physical trajectory.",
            "runtime_sha256":sha(CODE.parent/"r6_t0_r33/material_step.py"),
            "MOM6_P3":{"parent_manifest_sha256":read(CODE.parent/"r6_t0_r34/receipt.json")["archives"]["fair"]["manifest_sha256"],
                       "contract_B_sha256":sha(PARENT/"mom6.json"),"state":"qualified closed column",
                       "posts":"kg solvent and dissolved salt as exclusive extensive quantities with owner and clock",
                       "requires":"conservative remap, closed face ownership, heat/EOS and independent global geometry before physical coupling"},
            "history":history(),"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","M01":0,"WORLD_HISTORY_advances":0}


if __name__=="__main__":
    write(Path(sys.argv[2]),decision(Path(sys.argv[1])))
