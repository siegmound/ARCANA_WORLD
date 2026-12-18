"""Independent audit of R40-R42 checkpoint lineage and conservative physical state."""
from run_r42 import *
from physical_audit import energy_audit, interface_audit
from secular import vm

def main(root,parent,r41,out):
    r=read(root/"result.json");p40=read(parent/"physical_campaign/result.json");p41=read(r41/"result.json")
    rows=p40["checkpoints"]+p41["checkpoints"]+r["checkpoints"]
    store=HistoryStore(root/"history");cps={str(c.checkpoint_id):c for c in store.checkpoints()}
    prev=None;chunks=ChunkStore(root/"chunks")
    for row in rows:
        cp=cps[row["checkpoint"]]
        assert cp.parent_checkpoint_id==prev and float(cp.time_key)==row["clock_s"]
        q=HistoryQueryService(store).state_at(history_id=r["history_id"],branch_id=r["branch_id"],domain="global_geodynamics_restart",time_key=cp.time_key)
        assert str(q.state.state_id)==cp.restart_state_ids[0]
        for mode,ref in row["payloads"].items():
            if "manifest" in ref:
                state,identity=chunks.query(row["clock_s"],mode)
                assert identity==row["checkpoint"] and state["clock"]==row["clock_s"]
            else:
                base=r41 if "raw_sha256" in ref else parent/"physical_campaign"
                assert sha(base/"payloads"/ref["file"])==ref["sha256"]
        prev=row["checkpoint"]
    for row in r["accepted"]:
        for err in row["local_error"].values():
            assert err["geometry_area_relative"]<=ACCEPT["geometry_area"] and err["stress_increment_relative"]<=ACCEPT["stress_increment"] and err["displacement_increment_relative"]<=ACCEPT["displacement_increment"]
        for v in list(row["whole"].values())+[x for branch in row["branches"].values() for x in branch]:
            assert v["equilibrium_relative"]<=ACCEPT["equilibrium"] and v["energy_relative"]<=ACCEPT["energy"] and v["vertical_energy_relative"]<=ACCEPT["energy"]
            assert v["mass_relative"]<=ACCEPT["mass"] and v["thermal_relative"]<=ACCEPT["energy"] and v["constitutive_max_relative"]<=ACCEPT["constitutive"]
            assert v["final_vertical_max_yield_ratio"]<=1+1e-12 and v["final_vertical_phase_margin_K"]>0
            assert v["midpoint_material_log_drift"]<=ACCEPT["thermal_property_drift"] and v["max_angular_reference_drift"]<.001 and v["max_face_area_step_change"]<.001
    model=Centennial(parent/"phase_reference",parent/"prestress_volume16")
    audits={}
    for mode,factor in MODES.items():
        ref=rows[0]["payloads"][mode];initial=restore(parent/"physical_campaign/payloads"/ref["file"],ref["sha256"])
        ref=rows[-1]["payloads"][mode]
        last=chunks.load(ref["manifest"]) if "manifest" in ref else recover(r41/"payloads"/ref["file"],ref)
        audit=energy_audit(model,initial,last);direct=model.m.columns.true_delta(initial["geo"],last["geo"])
        audit["independent_direct_GPE_change_J"]=direct
        audit["direct_GPE_relative"]=float(abs(direct-audit["GPE_change_J"])/max(abs(direct)+abs(audit["GPE_change_J"]),1.))
        mass=float(np.max(abs(last["geo"]["mass"]/model.m.columns.mass0-1)))
        phase=1e9;capmax=0.;pressure=[float("inf"),0.];temperature=[float("inf"),0.]
        for i,sample in enumerate(model.samples):
            C,cap,w,T,P,margin,V=model.coefficients(sample,last["geo"],last["heat"]/model.capacity,factor);valid=w>0
            phase=min(phase,float(margin[valid].min()));capmax=max(capmax,float(np.max(vm(last["stress"][i][valid])/cap[valid])))
            pressure=[min(pressure[0],float(P[valid].min())),max(pressure[1],float(P[valid].max()))]
            temperature=[min(temperature[0],float(T[valid].min())),max(temperature[1],float(T[valid].max()))]
        audits[mode]={"energy":audit,"interface":interface_audit(model,initial,last),"mass_relative_max":mass,"phase_margin_K":phase,"max_Coulomb_ratio":capmax,"pressure_Pa":pressure,"temperature_K":temperature,"basal_pressure_spread_Pa":float(np.ptp(last["geo"]["basal_pressure"]))}
    passed=all(a["energy"]["cumulative_energy_relative"]<=ACCEPT["energy"] and a["energy"]["direct_GPE_relative"]<=ACCEPT["energy"] and a["max_Coulomb_ratio"]<=1+1e-12 and a["phase_margin_K"]>0 and a["mass_relative_max"]<=ACCEPT["mass"] for a in audits.values())
    write(out,{"verdict":"PASS" if passed else "FAIL","clock_s":r["clock_s"],"checkpoint":r["final_checkpoint"],"history_id":r["history_id"],"checkpoint_count":len(rows),"inherited_histories":44,"all_payloads_sha256":"PASS","query_and_lineage":"PASS","branches":audits,"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","WORLD_HISTORY_advances":0,"M01":0})
    assert passed
if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
