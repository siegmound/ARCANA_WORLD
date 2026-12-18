"""Frozen R37 physical candidate, checkpoint T1 and restart T2."""
from pathlib import Path
import math
import sys
import json
import numpy as np
from decimal import Decimal as Dec, localcontext
from scipy.linalg import expm
from viscoelastic import Candidate,serialize,restore,read,sha,write,ACCEPT,CODE,YEAR
from nonlinear import REPO,RADIUS
from material_step import measure
from arcana_worldsim.r6.state import AuthorityClass,SupportClass,TimeSupport,SpatialSupport,DomainStateEnvelope
from arcana_worldsim.r6.checkpoint import CheckpointEnvelope
from arcana_worldsim.r6.temporal import EventRecord
from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.identity import HistoryId,BranchId,thaw_json
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.query import HistoryQueryService


def fixture():
    # Independently solve the constant total strain plane-stress Maxwell
    # relaxation with a matrix exponential and a midpoint update.
    G,K,eta=30e9,50e9,3e15
    lam=K-2*G/3
    L=2*G*lam/(lam+2*G)
    C=np.array([[2*G+L,L,0],[L,2*G+L,0],[0,0,G]])
    H=np.array([[2/3,-1/3,0],[-1/3,2/3,0],[0,0,2.]])/(2*eta)
    A=C@H
    s0=np.array([1e6,-2e5,3e5])
    dt=1000.
    I=np.eye(3)
    def step(s,h):return np.linalg.solve(I+h*A/2,(I-h*A/2)@s)
    exact=expm(-A*dt)@s0
    coarse=step(s0,dt)
    fine=step(step(s0,dt/2),dt/2)
    e0=np.linalg.norm(coarse-exact);e1=np.linalg.norm(fine-exact)
    assert e1/e0<.26 and np.linalg.norm(fine-exact)/np.linalg.norm(s0)<1e-5
    # Independent work and dissipation identity at fixed strain.
    mid=(s0+coarse)/2
    stored=float(mid@np.linalg.solve(C,coarse-s0))
    diss=float(dt*mid@H@mid)
    assert diss>0 and abs(stored+diss)/diss<1e-12
    return {"analytical_midpoint_error_relative":float(e1/np.linalg.norm(s0)),"halving_error_ratio":float(e1/e0),
            "energy_residual_relative":abs(stored+diss)/diss,"fixture":"fixed-total-strain Maxwell plane-stress, independent matrix exponential"}


def precise_geometry(candidate,state):
    # All arguments of the small-angle functions are below 0.01 radians
    # on this patch and short horizon. Decimal arithmetic preserves local
    # changes below binary64 unit-coordinate resolution.
    with localcontext() as ctx:
        ctx.prec=55
        def vec(x):return [Dec(float(a)) for a in x]
        def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))
        def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
        def scale(a,s):return [x*s for x in a]
        def add(a,b):return [x+y for x,y in zip(a,b,strict=True)]
        def sin(x):
            assert abs(x)<Dec(".01")
            return sum((-1)**k*x**(2*k+1)/Dec(math.factorial(2*k+1)) for k in range(18))
        def cos(x):
            assert abs(x)<Dec(".01")
            return Dec(1)+sum((-1)**k*x**(2*k)/Dec(math.factorial(2*k)) for k in range(1,18))
        def atan(x):
            assert abs(x)<Dec(".01")
            return sum((-1)**k*x**(2*k+1)/Dec(2*k+1) for k in range(30))
        base=state["patch"]
        original=candidate.patch
        local=(state["displacement"].reshape(-1,2)@candidate.model.basis)[candidate.loc]
        axis=scale(vec(candidate.model.packet["euler_rad_per_year"]),1/Dec(YEAR))
        omega=dot(axis,axis).sqrt()
        k=scale(axis,1/omega)
        angle=omega*Dec(state["clock_s"])
        verts=[];world=[]
        for p,d in zip(original.vertices,local,strict=True):
            u=vec(p);u=scale(u,1/dot(u,u).sqrt());delta=vec(d);delta=add(delta,scale(u,-dot(u,delta)))
            r=dot(delta,delta).sqrt()/Dec(RADIUS)
            n=add(scale(u,cos(r)),scale(delta,(sin(r)/r if r else Dec(1))/Dec(RADIUS)))
            verts.append(n)
            world.append(add(add(scale(n,cos(angle)),scale(cross(k,n),sin(angle))),
                             scale(k,(1-cos(angle))*dot(k,n))))
        areas=[];volumes=[];thickness=[]
        for i,tri in enumerate(original.triangles):
            a,b,c=(verts[j] for j in tri)
            solid=2*atan(dot(a,cross(b,c))/(1+dot(a,b)+dot(b,c)+dot(c,a)))
            assert solid>0
            top=Dec(original.surface_radius_m[i])
            areas.append(str(solid*top**2))
            vv=[];tt=[]
            for j in (0,1):
                rho=Dec(original.density_kg_m3[i][j])*(-Dec(float(state["volume_log_change"][i,j]))).exp()
                volume=Dec(original.mass_kg[i][j])/rho
                bottom=((top**3-3*volume/solid).ln()/3).exp()
                vv.append(str(volume));tt.append(str(top-bottom));top=bottom
            volumes.append(vv);thickness.append(tt)
        regular=measure(base)
        assert np.allclose(np.array(areas,dtype=float),regular["area_m2"],rtol=1e-12,atol=0.)
        assert np.allclose(np.array(volumes,dtype=float),regular["volume_m3"],rtol=1e-12,atol=0.)
        return {"precision_decimal_digits":55,"co_moving_unit_xyz":[[str(x) for x in v] for v in verts],
                "global_unit_xyz":[[str(x) for x in v] for v in world],"area_m2":areas,
                "volume_m3":volumes,"thickness_m":thickness,
                "reference":"stored base unit vectors, separate co-moving displacement and Euler rotation"}

def persist(store,contract,state,report,previous=None):
    identity={"solver_sha256":contract["solver_sha256"],"R33_operator_sha256":contract["R33_operator_sha256"],
              "runner_sha256":sha(Path(__file__))}
    config={"scope":contract["scope"],"model":contract["model"],"limits":contract["limits"]}
    history=str(HistoryId.from_payload({"scenario":"R37_regional_viscoelastic","contract":contract}))
    branch=str(BranchId.from_payload({"history":history,"branch":"isolated_authorial_model"}))
    parent=() if previous is None else (str(previous[0].state_id),)
    provenance=ProvenanceRecord.create(activity="R37_regional_viscoelastic",
        input_refs=parent,source_refs=(contract["R36_archive_sha256"],contract["R35_contract_sha256"],contract["elastic_diagnostic_sha256"]),
        parent_provenance_ids=() if previous is None else previous[0].provenance_ids,
        attributes={"authority":"ratified original ARCANA regional model","canonical":False})
    clock=TimeSupport(str(state["clock_s"]),"seconds_since_regional_T0","SNAPSHOT")
    spatial=SpatialSupport("R35_plate5_central",state["patch"].element_ids,"eight original triangles")
    scope=dict(history_id=history,branch_id=branch,time_support=clock,spatial_support=spatial,
        authority_class=AuthorityClass.DERIVED_AUTHORITY,support_class=SupportClass.DERIVED_SUPPORTED,
        provenance_ids=(str(provenance.record_id),),parent_state_ids=parent,
        model_derived=True,applicability={"regional_only":True,"short_time_elastic_dominated":True,"canonical":False})
    snapshot=DomainStateEnvelope.create(domain="regional_geology",value={"state":state["patch"].snapshot(),
          "physical_geometry":report["precision_geometry"],"thermal_anomaly_J":state["heat_J"].tolist(),
          "volume_log_change":state["volume_log_change"].tolist(),"elastic_energy_delta_J":state["elastic_energy_delta_J"].tolist(),
          "regional_scope":"ratified model candidate"},**scope)
    restart=DomainStateEnvelope.create(domain="regional_geology_restart",value=serialize(state),**scope)
    compatibility={"contract_sha256":sha(candidate_work/"physical_contract.json"),"isolated_model":True}
    checkpoint=CheckpointEnvelope.create(history_id=history,branch_id=branch,time_key=clock.time_key,
        restart_state_ids=(str(restart.state_id),),retained_history_state_ids=(str(snapshot.state_id),),
        runtime_identity=identity,configuration=config,seed_lineage={},upstream_dependency_ids=parent,
        restart_compatibility=compatibility,parent_checkpoint_id=None if previous is None else str(previous[1].checkpoint_id))
    records=[provenance,snapshot,restart,checkpoint]
    if previous:
        records.append(EventRecord.create(history_id=history,branch_id=branch,time_key=clock.time_key,
                        before_state_ids=parent,after_state_ids=(str(snapshot.state_id),),provenance_refs=(str(provenance.record_id),),
                        validation_status="REGIONAL_MODEL_VALIDATED",details={"canonical":False}))
    store.append_transaction(tuple(records))
    return snapshot,checkpoint


def compare(candidate,a,b):
    # Compare small increments directly instead of normalizing by prestress.
    changes=[]
    for key in ("displacement","creep_strain","heat_J","volume_log_change","elastic_energy_delta_J"):
        aa,bb=a[key],b[key]
        error=float(np.linalg.norm(aa-bb)/max(np.linalg.norm(bb),1e-100))
        changes.append((key,error))
    da=a["stress"]-candidate.s0
    db=b["stress"]-candidate.s0
    # Use stress increments, including the small physical relaxation.
    changes.append(("stress_increment",float(np.linalg.norm(da-db)/max(np.linalg.norm(db),1e-100))))
    return dict(changes)


def main(work):
    global candidate_work
    candidate_work=work
    c=Candidate(work)
    contract=read(work/"physical_contract.json")
    launch=read(work/"launch_contract.json")
    assert contract["solver_sha256"]==sha(CODE/"viscoelastic.py")
    assert launch["runner_sha256"]==sha(Path(__file__)) and launch["physical_contract_sha256"]==sha(work/"physical_contract.json")
    assert read(work/"authority.json")["T0_T1_T2"].startswith("conditional")
    assert read(work/"fixture.json")["energy_residual_relative"]<1e-12
    assert contract["physical_admission"]=="SHORT_TIME_MODEL_AUTHORITY_AND_BOUND_PASS"
    dt=contract["limits"]["dt_s"]
    initial=c.initial()
    # Record actual T0 in the regional branch after the frozen gate.
    store=HistoryStore(work/"history")
    initial_report={"precision_geometry":precise_geometry(c,initial)}
    t0=persist(store,contract,initial,initial_report)
    write(work/"T0.json",serialize(initial))
    # First transition and independent local halving check before admission.
    t1,r1=c.step(initial,dt,"nominal",contract)
    half,h1=c.step(initial,dt/2,"nominal",contract)
    half2,h2=c.step(half,dt/2,"nominal",contract)
    cmp1=compare(c,t1,half2)
    upper1,up1=c.step(initial,dt,"upper",contract)
    uncertainty1=float(np.max(np.divide(vm_difference(c,t1,upper1),vm_stress(c,initial),out=np.zeros_like(vm_stress(c,initial)),where=vm_stress(c,initial)>0)))
    r1["halving"]=cmp1;r1["uncertainty_stress_relative"]=uncertainty1
    r1["precision_geometry"]=precise_geometry(c,t1)
    write(work/"T1_attempt.json",{"state":serialize(t1),"report":r1})
    assert max(cmp1.values())<=ACCEPT["stress_increment_halving"],cmp1
    assert uncertainty1<=ACCEPT["stress_uncertainty"]
    t1rec=persist(store,contract,t1,r1,t0)
    write(work/"T1.json",serialize(t1))
    # Open a fresh store and load the actual accepted T1 checkpoint.
    resumed=HistoryStore(work/"history")
    checkpoint=next(x for x in resumed.checkpoints() if x.checkpoint_id==t1rec[1].checkpoint_id)
    saved=next(x for x in resumed.states() if str(x.state_id) in checkpoint.restart_state_ids)
    restored=restore(thaw_json(saved.value))
    assert serialize(restored)==serialize(t1)
    t2,r2=c.step(restored,dt,"nominal",contract)
    cont1,_=c.step(initial,dt,"nominal",contract)
    cont2,_=c.step(cont1,dt,"nominal",contract)
    assert serialize(t2)==serialize(cont2)
    half3,h3=c.step(half2,dt/2,"nominal",contract)
    half4,h4=c.step(half3,dt/2,"nominal",contract)
    cmp2=compare(c,t2,half4)
    upper2,up2=c.step(upper1,dt,"upper",contract)
    uncertainty2=float(np.max(np.divide(vm_difference(c,t2,upper2),vm_stress(c,initial),out=np.zeros_like(vm_stress(c,initial)),where=vm_stress(c,initial)>0)))
    r2["halving"]=cmp2;r2["uncertainty_stress_relative"]=uncertainty2
    r2["precision_geometry"]=precise_geometry(c,t2)
    write(work/"T2_attempt.json",{"state":serialize(t2),"report":r2})
    assert max(cmp2.values())<=ACCEPT["stress_increment_halving"],cmp2
    assert uncertainty2<=ACCEPT["stress_uncertainty"]
    t2rec=persist(resumed,contract,t2,r2,t1rec)
    write(work/"T2.json",serialize(t2))
    checkpoints=list(resumed.checkpoints())
    assert len(checkpoints)==3 and t2rec[1].parent_checkpoint_id==str(t1rec[1].checkpoint_id)
    query=HistoryQueryService(resumed)
    assert query.state_at(history_id=t2rec[0].history_id,branch_id=t2rec[0].branch_id,domain="regional_geology",
                          time_key=str(t2["clock_s"])).state.state_id==t2rec[0].state_id
    write(work/"physical_result.json",{"status":"PASS_REGIONAL_AUTHORIAL_MODEL_T2",
        "scope":"short-time ratified viscoelastic regional model, no canonical promotion",
        "T0":str(t0[1].checkpoint_id),"T1":str(t1rec[1].checkpoint_id),"T2":str(t2rec[1].checkpoint_id),
        "history_id":t2rec[0].history_id,"branch_id":t2rec[0].branch_id,"timestep_s":dt,"final_clock_s":t2["clock_s"],
        "T1_report":r1,"T2_report":r2,"continuous_vs_restart_exact":True,
        "half_step_reports":[h1,h2,h3,h4],"upper_envelope_reports":[up1,up2],
        "CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","M01":0,"WORLD_HISTORY_advances":0})


def vm_stress(c,state):
    from viscoelastic import vm
    return vm(state["stress"])


def vm_difference(c,a,b):
    from viscoelastic import vm
    return vm(a["stress"]-b["stress"])


if __name__=="__main__":
    p=Path(sys.argv[2])
    if sys.argv[1]=="freeze":
        write(p/"fixture.json",fixture())
        write(p/"launch_contract.json",{"physical_contract_sha256":sha(p/"physical_contract.json"),"runner_sha256":sha(Path(__file__)),
              "fixture_sha256":sha(p/"fixture.json"),"scope":"T0 T1 T2, actual restart, two independent half steps per transition, bounded upper envelope"})
    else:
        main(p)
