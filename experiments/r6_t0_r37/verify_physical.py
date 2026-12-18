"""Independent readback of admitted short-time regional candidate checkpoints."""
from pathlib import Path
import math
import sys
import numpy as np
from decimal import Decimal as Dec,localcontext
from run_candidate import Candidate,restore,serialize,precise_geometry,read,sha,write,ACCEPT
from viscoelastic import vm
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.identity import thaw_json
from arcana_worldsim.r6.query import HistoryQueryService
from material_step import measure


def audit(work):
    c=Candidate(work)
    result=read(work/"physical_result.json")
    contract=read(work/"physical_contract.json")
    assert result["status"]=="PASS_REGIONAL_AUTHORIAL_MODEL_T2"
    assert result["continuous_vs_restart_exact"]
    store=HistoryStore(work/"history")
    checkpoints={str(x.checkpoint_id):x for x in store.checkpoints()}
    assert len(checkpoints)==3
    states={str(x.state_id):x for x in store.states()}
    accepted=[]
    for label in ("T0","T1","T2"):
        check=checkpoints[result[label]]
        restart=states[check.restart_state_ids[0]]
        current=restore(thaw_json(restart.value))
        assert serialize(current)==serialize(restore(read(work/(label+".json"))))
        accepted.append(current)
    assert checkpoints[result["T2"]].parent_checkpoint_id==result["T1"]
    assert checkpoints[result["T1"]].parent_checkpoint_id==result["T0"]
    query=HistoryQueryService(store)
    assert str(query.state_at(history_id=result["history_id"],branch_id=result["branch_id"],domain="regional_geology",
                              time_key=str(result["final_clock_s"])).state.state_id)==checkpoints[result["T2"]].retained_history_state_ids[0]
    checks=[]
    for old,new in zip(accepted[:-1],accepted[1:]):
        dt=new["clock_s"]-old["clock_s"]
        m=c.model
        du=new["displacement"]-old["displacement"]
        e=np.einsum("tij,tj->ti",c.B,du[c.dofs])
        mid=(old["stress"]+new["stress"])/2
        creep=(new["creep_strain"]-old["creep_strain"])/dt
        reference=c.creep(mid,"nominal")
        scale=np.linalg.norm(reference,axis=-1)
        creep_error=float(np.max(np.divide(np.linalg.norm(creep-reference,axis=-1),scale,
                                             out=np.zeros_like(scale),where=scale>0)))
        ds=np.einsum("tijk,tik->tij",c.C,e[:,None,:]-dt*creep)
        stress_increment_error=float(np.linalg.norm(ds-(new["stress"]-old["stress"]))/np.linalg.norm(ds))
        # Recover elastic and dissipation increments without using the
        # previously printed energies or force ledger.
        elastic_delta=np.einsum("tij,tij->ti",mid,e[:,None,:]-dt*creep)
        local_diss=dt*np.einsum("tij,tij->ti",mid,creep)
        force=c.forces(mid)
        basal=-m.drag*(m.rigid+du/dt)
        reaction=force-m.gpe-basal
        normalized=float(np.linalg.norm(reaction[m.free])/np.linalg.norm(m.rhs[m.free]))
        parent_work=float(du@(m.gpe+basal+reaction))
        stored=float(np.sum(c.area[:,None]*c.w*elastic_delta))
        diss=float(np.sum(c.area[:,None]*c.w*local_diss))
        energy=abs(parent_work-stored-diss)/max(abs(parent_work)+abs(stored)+diss,1.)
        assert np.min(local_diss)>=-1e-22
        heat=np.zeros_like(new["heat_J"])
        old_u=np.zeros_like(heat)
        for pos,i in enumerate(c.central):
            for j in (0,1):
                mask=c.layer[i]==j+1
                heat[pos,j]=c.area[i]*(c.w[i,mask]@local_diss[i,mask])+c.thermal_power[pos,j]*dt
                old_u[pos,j]=c.area[i]*(c.w[i,mask]@elastic_delta[i,mask])
        heat_error=float(np.linalg.norm(new["heat_J"]-old["heat_J"]-heat)/max(np.linalg.norm(heat),1.))
        stored_error=float(np.linalg.norm(new["elastic_energy_delta_J"]-old["elastic_energy_delta_J"]-old_u)/max(np.linalg.norm(old_u),1.))
        assert max(energy,heat_error,stored_error)<=ACCEPT["energy"]
        assert normalized<=ACCEPT["equilibrium"] and max(creep_error,stress_increment_error)<=ACCEPT["constitutive"]
        assert new["patch"].mass_kg==old["patch"].mass_kg
        assert np.max(vm(new["stress"])/c.cap)<1
        # Reference-frame projection error is a reduced-model diagnostic
        # (full 3D rigid power is not a conservation equation of plane stress).
        frame_power=float(m.rigid@(m.gpe+basal+reaction))
        basal_power=float(np.sum(m.drag*(m.rigid+du/dt)**2))
        projection_fraction=abs(frame_power)/max(basal_power,1.)
        assert projection_fraction<.01
        checks.append({"creep_rate_relative":creep_error,"stress_increment_relative":stress_increment_error,
                       "mechanical_relative":normalized,"energy_relative":energy,"heat_relative":heat_error,
                       "stored_relative":stored_error,"dissipation_J":diss,"elastic_energy_change_J":stored,
                       "parent_deformation_work_J":parent_work,"rigid_projection_power_fraction":projection_fraction,
                       "mass_per_owner_exact":True})
    physical=[]
    with localcontext() as ctx:
        ctx.prec=55
        for state in accepted:
            geo=precise_geometry(c,state)
            full_temp=[]
            full_density=[]
            for i,element in enumerate(c.patch.element_ids):
                temp=[];density=[]
                for l in (0,1):
                    heat=Dec(float(state["heat_J"][i,l]))
                    capacity=Dec(c.patch.mass_kg[i][l])*Dec(c.patch.heat_capacity_J_kg_K[i][l])
                    temp.append(str(Dec(c.patch.temperature_K[i][l])+heat/capacity))
                    rho=Dec(c.patch.density_kg_m3[i][l])*(-Dec(float(state["volume_log_change"][i,l]))).exp()
                    density.append(str(rho))
                    volume=Dec(geo["volume_m3"][i][l])
                    assert abs(volume*rho/Dec(c.patch.mass_kg[i][l])-1)<Dec("1e-45")
                full_temp.append(temp);full_density.append(density)
            physical.append({"clock_s":state["clock_s"],"temperature_K_decimal":full_temp,
                             "density_kg_m3_decimal":full_density,"precision_geometry":geo})
    for label,snapshot in zip(("T0","T1","T2"),accepted,strict=True):
        assert np.allclose(measure(snapshot["patch"])["volume_m3"],np.asarray(snapshot["patch"].mass_kg)/np.asarray(snapshot["patch"].density_kg_m3),rtol=1e-12)
    return {"verdict":"PASS_INDEPENDENT_REGIONAL_MODEL_T2","T0":result["T0"],"T1":result["T1"],"T2":result["T2"],
            "history_lineage":"PASS","per_step":checks,"precise_physical_states":physical,
            "continuous_vs_restart_exact":True,"world_history_advanced":False,
            "scope":"authorially ratified viscoelastic short-time physical candidate; rigid projection witness retained separately from co-moving mechanical conservation"}


if __name__=="__main__":
    write(Path(sys.argv[2]),audit(Path(sys.argv[1])))
