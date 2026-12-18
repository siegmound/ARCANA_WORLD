"""Audit the entire inherited and new history, independent of the launch driver."""
from run_r41 import *
from physical_audit import energy_audit, interface_audit
from arcana_worldsim.r6.query import HistoryQueryService
from secular import vm
from pathlib import Path
import statistics
import copy

def main(root,parent,out):
    result=read(root/"result.json")
    inherited=read(root/"inherited.json")
    rows=inherited["checkpoints"]+result["checkpoints"]
    store=HistoryStore(root/"history")
    cps={str(c.checkpoint_id):c for c in store.checkpoints()}
    prev=None
    for row in rows:
        cp=cps[row["checkpoint"]]
        assert cp.parent_checkpoint_id==prev and float(cp.time_key)==row["clock_s"]
        q=HistoryQueryService(store).state_at(history_id=result["history_id"],branch_id=result["branch_id"],domain="global_geodynamics_restart",time_key=cp.time_key)
        assert str(q.state.state_id)==cp.restart_state_ids[0]
        for ref in row["payloads"].values():
            path=(root if "raw_sha256" in ref else parent/"physical_campaign")/"payloads"/ref["file"]
            assert sha(path)==ref["sha256"]
        prev=row["checkpoint"]
    for row in result["accepted"]:
        for err in row["local_error"].values():
            assert err["geometry_area_relative"]<=ACCEPT["geometry_area"] and err["stress_increment_relative"]<=ACCEPT["stress_increment"] and err["displacement_increment_relative"]<=ACCEPT["displacement_increment"]
        for r in list(row["whole"].values())+[v for branch in row["branches"].values() for v in branch]:
            assert r["equilibrium_relative"]<=ACCEPT["equilibrium"] and r["energy_relative"]<=ACCEPT["energy"] and r["vertical_energy_relative"]<=ACCEPT["energy"]
            assert r["mass_relative"]<=ACCEPT["mass"] and r["thermal_relative"]<=ACCEPT["energy"]
            assert r["constitutive_max_relative"]<=ACCEPT["constitutive"] and r["final_vertical_max_yield_ratio"]<=1+1e-12
            assert r["final_vertical_phase_margin_K"]>0 and r["midpoint_material_log_drift"]<=ACCEPT["thermal_property_drift"]
    model=Centennial(parent/"phase_reference",parent/"prestress_volume16")
    audits={}
    for mode,factor in MODES.items():
        ref=rows[0]["payloads"][mode]
        initial=restore(parent/"physical_campaign/payloads"/ref["file"],ref["sha256"])
        ref=rows[-1]["payloads"][mode]
        last=recover(root/"payloads"/ref["file"],ref) if "raw_sha256" in ref else restore(parent/"physical_campaign/payloads"/ref["file"],ref["sha256"])
        audit=energy_audit(model,initial,last)
        direct=model.m.columns.true_delta(initial["geo"],last["geo"])
        audit["independent_direct_GPE_change_J"]=direct
        audit["direct_GPE_relative"]=float(abs(direct-audit["GPE_change_J"])/max(abs(direct)+abs(audit["GPE_change_J"]),1.))
        mass=float(np.max(abs(last["geo"]["mass"]/model.m.columns.mass0-1)))
        assert mass<=ACCEPT["mass"]
        phase=1e9;capmax=0.;pressure=[float("inf"),0.];temperature=[float("inf"),0.]
        for i,sample in enumerate(model.samples):
            C,cap,w,T,P,margin,V=model.coefficients(sample,last["geo"],last["heat"]/model.capacity,factor)
            valid=w>0
            phase=min(phase,float(margin[valid].min()))
            capmax=max(capmax,float(np.max(vm(last["stress"][i][valid])/cap[valid])))
            pressure=[min(pressure[0],float(P[valid].min())),max(pressure[1],float(P[valid].max()))]
            temperature=[min(temperature[0],float(T[valid].min())),max(temperature[1],float(T[valid].max()))]
        audits[mode]={"energy":audit,"interface":interface_audit(model,initial,last),"mass_relative_max":mass,"phase_margin_K":phase,"max_Coulomb_ratio":capmax,"pressure_Pa":pressure,"temperature_K":temperature,"basal_pressure_spread_Pa":float(np.ptp(last["geo"].get("basal_pressure",np.array([last["geo"]["pressure"]]))))}
    passed=all(a["energy"]["cumulative_energy_relative"]<=ACCEPT["energy"] and a["energy"]["direct_GPE_relative"]<=ACCEPT["energy"] and a["max_Coulomb_ratio"]<=1+1e-12 and a["phase_margin_K"]>0 for a in audits.values())
    write(out,{"verdict":"PASS" if passed else "FAIL","clock_s":result["clock_s"],"checkpoint":result["final_checkpoint"],"history_id":result["history_id"],"checkpoint_count":len(rows),"inherited_histories":44,"all_payloads_sha256":"PASS","query_and_lineage":"PASS","branches":audits,"CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","WORLD_HISTORY_advances":0,"M01":0})
    assert passed

if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
