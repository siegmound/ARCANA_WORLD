"""Read-only R38 extension proposal from the accepted R37 T2 checkpoint."""
from pathlib import Path
import math
import sys
import numpy as np

CODE=Path(__file__).resolve().parent
sys.path.insert(0,str(CODE.parent/"r6_t0_r37"))
from verify_r37 import REPO,read,sha,write,exact_inventory,CAMPAIGN
from viscoelastic import Candidate,restore,serialize,vm,ACCEPT,R,YEAR,RADIUS
from run_candidate import precise_geometry
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.identity import thaw_json
from arcana_worldsim.r6.query import HistoryQueryService
from nonlinear import pre_for_nodes
from material_step import measure

DELIVERY=REPO.parent/"ARCANA_R6_T0_R37_DELIVERY_NEW01"
PARENT=DELIVERY/"fair-fresh-restore"/CAMPAIGN
T2="r6checkpoint_99d530077bb531e5c92e8988bd4e044d339dccbb9603ffd3356e422b102b468c"
TARGETS=(60.,600.,3600.)


def baseline():
    pin=read(CODE.parent/"r6_t0_r37/receipt.json")
    assert pin["remote_publication"]=="PASS" and pin["scientific_commit"]=="b2c04e6f0bdb7f7440a784a4f1c738705a644ea2"
    assert pin["evidence_commit"]=="147104ff05bb3f948dbec645df085422d38f1a45" and pin["T2"]==T2
    for scope,root in (("fair",PARENT),("github",DELIVERY/"github-remote-restore"/CAMPAIGN)):
        a=exact_inventory(root);b=pin["archives"][scope]
        assert a["files"]==b["files"] and a["manifest_sha256"]==b["manifest_sha256"]
        assert sha(DELIVERY/f"r37-{scope}.tar.zst")==b["archive_sha256"]
    assert pin["CANON_R_G_SCOPE"]=="PASS" and pin["T0_R_D"]=="CLOSED_1_OF_8"
    assert pin["replay"]["inherited_histories"]==44
    for name,digest in pin["reports"].items():
        assert sha(PARENT/(name+".json"))==digest
    return pin


def accepted_states(pin):
    store=HistoryStore(PARENT/"history")
    checkpoints={str(c.checkpoint_id):c for c in store.checkpoints()}
    assert len(checkpoints)==3
    states={str(s.state_id):s for s in store.states()}
    accepted=[]
    for label in ("T0","T1","T2"):
        check=checkpoints[pin[label]]
        state=states[check.restart_state_ids[0]]
        v=restore(thaw_json(state.value))
        assert serialize(v)==serialize(restore(read(PARENT/(label+".json"))))
        accepted.append(v)
    assert checkpoints[T2].parent_checkpoint_id==pin["T1"]
    assert checkpoints[pin["T1"]].parent_checkpoint_id==pin["T0"]
    query=HistoryQueryService(store)
    assert str(query.state_at(history_id=pin["new_history_id"],branch_id=pin["new_branch_id"],domain="regional_geology",
                              time_key=str(accepted[-1]["clock_s"])).state.state_id)==checkpoints[T2].retained_history_state_ids[0]
    return accepted


def parent_properties(candidate):
    """Horizontal reference measure as R37; spherical mass/heat owners."""
    from experiments.plate58_deforming_explore_v1.spherical_exterior import spherical_triangle_area
    m=candidate.model
    pre=pre_for_nodes(set(m.ids))
    area=[];mass=[];capacity=[];density=[];thermal=[];thickness=[];radius=[]
    for t in candidate.ts:
        nodes=m.packet["triangles"][str(t)]
        ix=[m.ids.index(n) for n in nodes]
        angle=spherical_triangle_area(m.radial[ix],1.)
        roof=RADIUS+np.mean([m.packet["isostatic_elevation_m"][i] for i in ix])
        radius.append(float(roof))
        a=angle*roof**2
        area.append(a)
        mm=[];cc=[];rr=[];tt=[];hh=[]
        for j,key in enumerate(("crust","mantle")):
            p=pre[nodes[0]]
            for n in nodes[1:]:
                # R35 actual selected patch has uniform PRE properties.
                assert all(pre[n][k]==p[k] for k in (f"{key}_density_kg_m3",f"{key}_cp_j_kg_k",f"layer{j+1}_z0_m",f"layer{j+1}_z1_m"))
            layer=f"layer{j+1}"
            lo=p[layer+"_z0_m"];hi=p[layer+"_z1_m"]
            d=p[key+"_density_kg_m3"]
            cp=p[key+"_cp_j_kg_k"]
            top=roof-lo;bottom=roof-hi
            v=angle/3*(top-bottom)*(top*top+top*bottom+bottom*bottom)
            mm.append(v*d);cc.append(v*d*cp);rr.append(d);tt.append(hi-lo)
            powers=[]
            for n in nodes:
                p=pre[n];z=hi-lo
                gradient=2*p[layer+"_c2_k_m2"]*z+3*p[layer+"_c3_k_m3"]*z*z
                powers.append(p[key+"_conductivity_w_m_k"]*gradient+p[key+"_heat_production_w_m3"]*z)
            hh.append(a*np.mean(powers))
        mass.append(mm);capacity.append(cc);density.append(rr);thermal.append(hh);thickness.append(tt)
    mass=np.array(mass);capacity=np.array(capacity);thermal=np.array(thermal)
    assert np.allclose(mass[candidate.central],candidate.patch.mass_kg,rtol=1e-12,atol=0.)
    # Match the accepted central stock exactly, preserving binary64 mass.
    mass[candidate.central]=np.array(candidate.patch.mass_kg)
    capacity[candidate.central]=np.array(candidate.patch.mass_kg)*np.array(candidate.patch.heat_capacity_J_kg_K)
    thermal[candidate.central]=candidate.thermal_power
    return {"area":np.array(area),"mass":mass,"capacity":capacity,"density":np.array(density),
            "thermal_power":thermal,"thickness":np.array(thickness),"radius":np.array(radius)}


def parent_anomaly(candidate,properties,accepted):
    heat=np.zeros_like(properties["mass"]);vol=np.zeros_like(heat);stored=np.zeros_like(heat)
    diss=np.zeros_like(heat)
    for old,new in zip(accepted[:-1],accepted[1:]):
        dt=new["clock_s"]-old["clock_s"]
        du=new["displacement"]-old["displacement"]
        strain=np.einsum("tij,tj->ti",candidate.B,du[candidate.dofs])
        creep=new["creep_strain"]-old["creep_strain"]
        mid=(old["stress"]+new["stress"])/2
        de=strain[:,None,:]-creep
        power=np.einsum("tij,tij->ti",mid,creep)
        storage=np.einsum("tij,tij->ti",mid,de)
        for i in range(len(candidate.ts)):
            for j in (0,1):
                mask=candidate.layer[i]==j+1;w=candidate.w[i,mask]
                q=float(candidate.area[i]*(w@power[i,mask]))
                thermal=q+properties["thermal_power"][i,j]*dt
                v=(de[i,mask,0]+de[i,mask,1])*(1-2*candidate.nu[i,mask])/(1-candidate.nu[i,mask])
                heat[i,j]+=thermal
                vol[i,j]+=float(w@v/w.sum())+3e-5*thermal/properties["capacity"][i,j]
                stored[i,j]+=float(candidate.area[i]*(w@storage[i,mask]))
                diss[i,j]+=q
    last=accepted[-1]
    matches={}
    for name,field in (("heat",heat),("volume_log_change",vol),("elastic_energy",stored)):
        key={"heat":"heat_J","volume_log_change":"volume_log_change","elastic_energy":"elastic_energy_delta_J"}[name]
        original=last[key]
        derived=field[candidate.central]
        error=float(np.linalg.norm(derived-original)/max(np.linalg.norm(original),1e-100))
        assert error<=1e-8,(name,error)
        matches[name]=error
        field[candidate.central]=original
    return {"heat_J":heat,"volume_log_change":vol,"elastic_energy_delta_J":stored,"creep_dissipation_J":diss},matches


def current_material(c,props,anomaly):
    deltaT=anomaly["heat_J"]/props["capacity"]
    rho=props["density"]*np.exp(-anomaly["volume_log_change"])
    # The conservative column approximation holds mass-per-area, and the
    # local overburden is evaluated from current layer thickness/density.
    # At the R37 T2 displacement, spherical area changes are sub-ULP.
    thickness=props["thickness"]*np.exp(anomaly["volume_log_change"])
    P=c.P.copy();T=c.T.copy();pore=c.pore.copy()
    for i,element in enumerate(c.ts):
        for j in (0,1):
            mask=c.layer[i]==j+1
            T[i,mask]+=deltaT[i,j]
            # Exact reference PRE pressure scaled by the hydrostatic mass
            # column; current thickness times density remains fixed here.
            factor=rho[i,j]*thickness[i,j]/(props["density"][i,j]*props["thickness"][i,j])
            if j==0:
                P[i,mask]*=factor
                pore[i,mask]*=factor
            else:
                p0=9.82*props["density"][i,0]*props["thickness"][i,0]
                P[i,mask]=p0+(c.P[i,mask]-p0)*factor
    return P,T,pore,rho,thickness


def proposal(work):
    pin=baseline();accepted=accepted_states(pin)
    c=Candidate(PARENT)
    last=accepted[-1]
    props=parent_properties(c)
    anomaly,matches=parent_anomaly(c,props,accepted)
    P,T,pore,rho,thick=current_material(c,props,anomaly)
    P0=c.P.copy();T0=c.T.copy();pore0=c.pore.copy()
    c.P,c.T,c.pore=P,T,pore
    sig=vm(last["stress"])
    upper=c.rates(last["stress"],"upper")
    nominal=c.rates(last["stress"],"nominal")
    relax=np.divide(sig,3*c.G*upper,out=np.full_like(sig,np.inf),where=(sig>0)&(upper>0))
    tangent=float(relax.min()/4)
    crossing=c.diagnostic["elastic_crossing_time_s"]
    qa=(crossing/tangent)**2
    assert qa<=ACCEPT["quasistatic_error"]
    result=read(PARENT/"physical_result.json")
    inherited_uncertainty=result["T2_report"]["uncertainty_stress_relative"]
    # Preserve the measured R37 cumulative local halving errors as a
    # conservative initial bound and retain the prior declared cap.
    lte=result["T2_report"]["halving"]
    stress_nominal=float(np.max(np.divide(vm(last["stress"]-c.s0),vm(c.s0),out=np.zeros_like(sig),where=vm(c.s0)>0)))
    # Bound cumulative stress drift with the fastest tangent relaxation
    # interval, including the already consumed physical horizon.
    remaining=(ACCEPT["stress_uncertainty"]-inherited_uncertainty-stress_nominal)*tangent
    horizon=last["clock_s"]+remaining
    dt=min(.0025*tangent,read(PARENT/"physical_contract.json")["limits"]["dt_s"])
    assert remaining>0 and dt>0
    contracts={"baseline":{"science":pin["scientific_commit"],"evidence":pin["evidence_commit"],"T2":T2,
                            "history_id":pin["new_history_id"],"branch_id":pin["new_branch_id"],"archive":pin["archives"]["fair"]},
               "clock_s":last["clock_s"],"original_horizon_s":read(PARENT/"physical_contract.json")["limits"]["short_horizon_s"],
               "remaining_original_horizon_s":0.,"selected_model":read(PARENT/"physical_contract.json")["model"],
               "parent_cells":len(c.ts),"depth_samples":int(P.size),"central_cells":len(c.central),
               "parent_mass_reconstruction":"Spherical PRE reference sector mass, then thermal and mechanical increments reconstructed from actual R37 T0/T1/T2 states. Actual T2 central state kept byte-identical.",
               "parent_reconstruction_relative":matches,"physical_properties":{"P_Pa":[float(P.min()),float(P.max())],
                   "T_K":[float(T.min()),float(T.max())],"rho_kg_m3":[float(rho.min()),float(rho.max())],
                   "max_stress_Pa":float(sig.max()),"max_strength_fraction":float(np.max(sig/c.cap)),
                   "nominal_creep_max_s":float(nominal.max()),"upper_creep_max_s":float(upper.max()),
                   "parent_heat_total_J":float(anomaly["heat_J"].sum()),"parent_elastic_change_J":float(anomaly["elastic_energy_delta_J"].sum()),
                   "parent_creep_dissipation_J":float(anomaly["creep_dissipation_J"].sum()),
                   "max_delta_T_K":float(np.max(np.abs(anomaly["heat_J"]/props["capacity"])))},
               "updated_limits":{"effective_relaxation_min_s":float(relax.min()),"tangent_min_s":tangent,
                   "elastic_crossing_s":crossing,"quasistatic_inertia_scale":qa,"starting_dt_s":dt,
                   "local_window_cap_s":.005*tangent,"forcing_expiry_s":YEAR,
                   "remaining_forcing_s":YEAR-last["clock_s"],"conservative_proposed_absolute_horizon_s":horizon,
                   "extension_s":remaining,"targets_s":list(TARGETS)},
               "inherited_uncertainty":{"upper_branch_stress_relative":inherited_uncertainty,
                     "nominal_stress_drift_relative":stress_nominal,"halving_relative":lte,
                     "rigid_projection_power_fraction":read(PARENT/"physical_independent.json")["per_step"][-1]["rigid_projection_power_fraction"]},
               "acceptance":ACCEPT,
               "budget":{"CPU":1,"wall_s":600,"virtual_memory_GiB":16,"max_accepted_steps":256,"max_rejections":32,
                         "each_step":"one midpoint step plus two half steps, independent upper branch and actual restart comparison",
                         "sensitivity_initialization":"replay only previously retained R37 upper and refined branches, never reset main T2"},
               "pending":"explicit conditional extension authority; no R38 evolution beyond accepted T2 yet",
               "code_sha256":sha(Path(__file__))}
    # Full depth/owner state for continuation, separate from immutable R37.
    np.savez_compressed(work/"parent_T2.npz",**props,**anomaly,P=P,T=T,pore=pore,rho=rho,current_thickness=thick)
    write(work/"extension_contract.json",contracts)
    return contracts


if __name__=="__main__":
    proposal(Path(sys.argv[1]))
