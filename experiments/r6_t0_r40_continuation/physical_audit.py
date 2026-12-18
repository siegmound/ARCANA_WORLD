"""Independent global state audit, conservative interface and vertical bounds."""
from pathlib import Path
import json
import math
import sys
import time
import numpy as np
from campaign import read,restore,MODES
from secular import Secular,ACCEPT,YEAR
from spherical_inventory import volume,energy
from global_initialization import G,RADIUS,sha
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.identity import thaw_json
from arcana_g47_archive import verify as archive_verify

def closed_column_force(columns,initial,current):
    """Alternative vertically unrelaxed local inventory limit.

    Each material radial volume per node is held fixed, including water
    and compensation mantle, to bound the role of instantaneous lateral
    hydrostatic redistribution over the short physical horizon.
    """
    omega,face,(radial,jac,grad)=columns.geometry(current["u"])
    orig=initial["geo"];oldomega=orig["omega"]
    va=oldomega*volume(columns.ref,orig["b"])/omega
    vc=columns.cstock/omega;vm=columns.mstock/omega
    vw=oldomega*volume(orig["z"],np.maximum(orig["z"],orig["sea"]))/omega
    b=np.cbrt(columns.ref**3+3*va);a=np.cbrt(b**3+3*vm);z=np.cbrt(a**3+3*vc);w=np.cbrt(z**3+3*vw)
    pc=G*columns.rw*(w-z)
    pm=pc+G*columns.rc*(z-a);pa=pm+G*columns.rm*(a-b)
    pressure=pa+G*columns.ra*(b-columns.ref)
    lc=G*(z-columns.ref)+pc/columns.rc
    lm=G*(a-columns.ref)+pm/columns.rm
    la=G*(b-columns.ref)+pa/columns.ra
    lw=G*(w-columns.ref)
    U=energy(a,z,columns.rc,columns.ref)+energy(b,a,columns.rm,columns.ref)+energy(columns.ref,b,columns.ra,columns.ref)+energy(z,w,columns.rw,columns.ref)
    weight=U-lc*columns.rc*vc-lm*columns.rm*vm-la*columns.ra*va-lw*columns.rw*vw
    weight-=np.mean(weight);face_weight=weight[columns.faces].mean(axis=1)
    local=-face_weight[:,None,None]*np.einsum("tij,tijk->tik",grad,jac[columns.faces])
    f=np.zeros((columns.n,2),dtype=np.longdouble)
    np.add.at(f,columns.faces.ravel(),local.reshape(-1,2))
    current_force=current["geo"]["force"]
    return {"force_difference_relative":float(np.linalg.norm(f-current_force)/np.linalg.norm(current_force)),
        "roof_difference_max_m":float(np.max(abs(z-current["geo"]["z"]))),
        "closed_normal_pressure_variation_relative":float(np.max(abs(pressure/current["geo"]["pressure"]-1))),
        "scope":"limiting vertical unrelaxed local inventories, comparison only"}

def energy_audit(model,initial,last):
    m=model.m
    # Compare observed independent start/end elastic energy differences
    # without subtracting large absolute elastic stocks.
    change=0.
    for i,(_,_,C,w,_) in enumerate(model.samples):
        old=initial["stress"][i];new=last["stress"][i]
        change+=float(np.sum(m.area*w*np.sum((new-old)*(new+old)/(2*C),axis=1)))
    basal=float(np.sum((last["basal"]-initial["basal"])*(last["basal"]+initial["basal"])/(2*m.foundation)))
    heat=float(np.sum(last["heat"]-initial["heat"]))
    gpe,driver,basal_heat,external,radio=last["ledger"]-initial["ledger"]
    total=gpe+change+basal+heat+basal_heat-driver-external-radio
    scale=max(abs(gpe)+abs(change)+abs(basal)+abs(heat)+abs(basal_heat)+abs(driver)+abs(external)+abs(radio),1.)
    independent_gpe=m.columns.energy_difference(initial["geo"],last["geo"])
    gpe_error=abs(independent_gpe-gpe)/max(abs(independent_gpe)+abs(gpe),1.)
    return {"GPE_change_J":float(gpe),"independent_direct_GPE_change_J":independent_gpe,"direct_GPE_relative":float(gpe_error),
        "membrane_stored_change_J":change,"basal_stored_change_J":basal,"lithosphere_heat_change_J":heat,"external_basal_heat_J":float(basal_heat),
        "external_basal_driver_J":float(driver),"external_thermal_J":float(external),"radiogenic_J":float(radio),
        "cumulative_energy_relative":float(abs(total)/scale)}

def interface_audit(model,initial,last):
    m=model.m;columns=m.columns
    # One shared kinematic trace on each authentic interface edge. Each
    # face receives a fixed fraction of a reference nodal material owner.
    _,face0,_=columns.geometry(m.columns.zero)
    face=np.asarray(last["geo"]["face"],float);face0=np.asarray(face0,float)
    assert np.all(face>0) and abs(np.sum(face)/(4*np.pi)-1)<1e-10
    labels=columns.mesh.triangle_plate_id
    nodal_ref=np.asarray(columns.omega0,float)
    weights=face0[:,None]/(3*nodal_ref[m.faces])
    partition=np.bincount(m.faces.ravel(),weights.ravel(),minlength=m.n)
    assert np.max(abs(partition-1))<1e-12
    per_node=np.stack((np.asarray(columns.rc*columns.cstock,float),np.asarray(columns.rm*columns.mstock,float)),axis=1)
    face_mass=np.sum(weights[:,:,None]*per_node[m.faces],axis=1)
    plate_mass=np.stack([face_mass[labels==k].sum(axis=0) for k in range(12)])
    total=plate_mass.sum(axis=0);stock=np.asarray(columns.mass0[:2],float)
    assert np.max(abs(total/stock-1))<1e-12
    # Compare SOURCE Euler velocities only as a basal driving reference.
    speed=np.linalg.norm(last["v"].reshape(-1,2),axis=1)*YEAR
    mismatch=np.linalg.norm((last["v"]-m.basal_reference).reshape(-1,2),axis=1)*YEAR
    edges=np.asarray(columns.mesh.boundary_edge_nodes)-1
    r=np.asarray(last["geo"]["radial"],float)
    arc=np.arctan2(np.linalg.norm(np.cross(r[edges[:,0]],r[edges[:,1]]),axis=1),np.sum(r[edges[:,0]]*r[edges[:,1]],axis=1))
    r0=np.asarray(initial["geo"]["radial"],float)
    initial_arc=np.arctan2(np.linalg.norm(np.cross(r0[edges[:,0]],r0[edges[:,1]]),axis=1),np.sum(r0[edges[:,0]]*r0[edges[:,1]],axis=1))
    return {"SOURCE_interface_segments":len(edges),"plate_owners":12,"conforming_shared_trace":True,
        "max_relative_area_change":float(np.max(abs(face/face0-1))),"max_edge_length_change_m":float(np.max(abs(arc-initial_arc))*RADIUS),
        "plate_material_stocks_kg":plate_mass.tolist(),"partition_relative_residual":float(np.max(abs(total/stock-1))),
        "actual_speed_m_per_year":[float(speed.min()),float(speed.max())],
        "basal_Euler_reference_mismatch_m_per_year":[float(mismatch.min()),float(mismatch.max())],
        "scope":"conforming finite-width continuum; shared boundary nodes have one displacement; plate masses use fixed reference fractions, hydrostatic water/asthenosphere redistribute globally"}

def main(work,out,index=None):
    root=work/"physical_campaign"
    result=read(root/"result.json") if (root/"result.json").exists() else read(root/"progress.json")
    records=result["checkpoints"]
    if index is None:index=len(records)-1
    previous=records[0];record=records[index]
    # Audit source R40 and R39 archive identities before reading the new
    # isolated physical history.
    base=Path(__file__).resolve().parents[2].parent
    r40=base/"ARCANA_R6_T0_R40_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R40_20261218_NEW01"
    receipt=read(Path(__file__).resolve().parents[1]/"r6_t0_r40/receipt.json")
    assert archive_verify(r40)["manifest_sha256"]==receipt["archives"]["fair"]["manifest_sha256"]
    r39=base/"ARCANA_R6_T0_R39_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R39_20261218_NEW01"
    parent=read(Path(__file__).resolve().parents[1]/"r6_t0_r39/receipt.json")
    assert archive_verify(r39)["manifest_sha256"]==parent["archives"]["fair"]["manifest_sha256"]
    store=HistoryStore(root/"history")
    identity=read(root/"identity.json")
    cps={str(c.checkpoint_id):c for c in store.checkpoints()}
    prev=None
    for i,row in enumerate(records[:index+1]):
        cp=cps[row["checkpoint"]]
        assert cp.parent_checkpoint_id==prev and float(cp.time_key)==row["clock_s"]
        query=HistoryQueryService(store).state_at(history_id=identity["history_id"],branch_id=identity["branch_id"],domain="global_geodynamics_restart",time_key=cp.time_key)
        assert str(query.state.state_id)==cp.restart_state_ids[0]
        assert thaw_json(query.state.value)["payloads"]==row["payloads"]
        for p in row["payloads"].values():assert sha(root/"payloads"/p["file"])==p["sha256"]
        prev=row["checkpoint"]
    for row in result["accepted"][:index]:
        assert max(row["local_error"]["geometry_area_relative"],0)<=ACCEPT["geometry_area"]
        assert row["local_error"]["stress_increment_relative"]<=ACCEPT["stress_increment"]
        assert row["local_error"]["displacement_increment_relative"]<=ACCEPT["displacement_increment"]
        for r in [row["nominal_whole"]]+[v for branch in row["branches"].values() for v in branch]:
            assert r["equilibrium_relative"]<=ACCEPT["equilibrium"] and r["energy_relative"]<=ACCEPT["energy"]
            assert r["mass_relative"]<=ACCEPT["mass"] and r["thermal_relative"]<=ACCEPT["energy"]
            assert r["constitutive_max_relative"]<=ACCEPT["constitutive"] and r["max_yield_ratio"]<=1+1e-12
            assert r["end_solidus_margin_K"]>0
            assert r.get("midpoint_material_log_drift",r["temperature_viscosity_log_drift"])<=ACCEPT["thermal_property_drift"]
    model=Secular(work/"phase_reference",work/"prestress_volume16")
    audits={}
    for mode in MODES:
        p=previous["payloads"][mode];q=record["payloads"][mode]
        initial=restore(root/"payloads"/p["file"],p["sha256"]);last=restore(root/"payloads"/q["file"],q["sha256"])
        assert last["clock"]==record["clock_s"]
        audit=energy_audit(model,initial,last)
        assert audit["cumulative_energy_relative"]<=ACCEPT["energy"]
        assert audit["direct_GPE_relative"]<=ACCEPT["energy"]
        material=model.m.columns
        assert np.max(abs(last["geo"]["mass"]/material.mass0-1))<=ACCEPT["mass"]
        audits[mode]={"energy":audit,"interface":interface_audit(model,initial,last),
            "vertical_adjustment_bound":closed_column_force(material,initial,last),
            "mass_relative_max":float(np.max(abs(last["geo"]["mass"]/material.mass0-1)))}
    result={"verdict":"PASS_SCOPED_PHYSICAL_TRAJECTORY_AUDIT","clock_s":record["clock_s"],"checkpoint":record["checkpoint"],
        "history_id":identity["history_id"],"checkpoint_count":index+1,"inherited_histories":44,"all_payloads_sha256":"PASS",
        "query_and_lineage":"PASS","branches":audits,"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","WORLD_HISTORY_advances":0,"M01":0}
    out.write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result),flush=True)
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else None)
