"""Work-conjugate invariant law and a prescribed-geometry thermal exchange."""
from pathlib import Path
import json
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r7"))
from r7_science import olivine,Executor
from admission import digest,load,state_digest
from history import Coordinator, prepare

PIN=load(HERE/"local_pin.json")

def tensor_creep(stress, pressure, temperature, grain, water, composition):
    a=np.asarray(stress,dtype=float)
    if a.shape!=(3,3) or not np.isfinite(a).all() or not np.allclose(a,a.T,atol=0,rtol=1e-13):
        raise ValueError("CAUCHY_STRESS_SYMMETRY")
    tau=a-np.trace(a)*np.eye(3)/3
    q=np.sqrt(1.5*np.sum(tau*tau))
    if q==0:
        # Probe state domain even for hydrostatic stress.
        olivine(1.,pressure,temperature,grain,water,composition)
        return dict(rate=np.zeros_like(a),q=0.,equivalent_rate=0.,viscosity=None,
                    power=0.,mechanism="zero_deviatoric_stress")
    info=olivine(q,pressure,temperature,grain,water,composition)
    terms=info["rates_s_inverse"]
    rate=sum(terms.values())
    tensor=1.5*rate*tau/q
    return dict(rate=tensor,q=q,equivalent_rate=rate,viscosity=q/(3*rate),
                power=float(np.sum(tau*tensor)),mechanism=max(terms,key=terms.get),terms=terms)

def run(out,parent,inventory):
    out.mkdir()
    source=parent/"subsystem_final/candidate.json"
    manifest=load(parent/"MANIFEST.json")
    source_key=source.relative_to(parent).as_posix()
    if digest(source)!=manifest["files"][source_key]:
        raise ValueError("PARENT_COUPON")
    sample=load(source)
    cells=sample["coupons"]
    V=PIN["volume_m3"]
    mass=[m["density_kg_m3"]*v for m,v in zip(cells,V,strict=True)]
    conductance=PIN["face_m2"]/sum(dx/k for dx,k in zip(PIN["centre_distance_m"],PIN["conductivity_W_m_K"],strict=True))
    power=conductance*(cells[0]["temperature_k"]-cells[1]["temperature_k"])
    tau=np.diag([1.,-.5,-.5])*50e6
    q=tensor_creep(tau,2e9,1473,.001,0,"olivine_HK03_comparison")
    theta=.57
    Q=np.array([[np.cos(theta),-np.sin(theta),0],[np.sin(theta),np.cos(theta),0],[0,0,1]])
    rotated=tensor_creep(Q@tau@Q.T,2e9,1473,.001,0,"olivine_HK03_comparison")
    rate=q.pop("rate")
    residual=float(np.linalg.norm(rotated["rate"]-Q@rate@Q.T)/np.linalg.norm(rate))
    dissipation=abs(q["power"]/(q["q"]*q["equivalent_rate"])-1.)
    if max(residual,dissipation)>PIN["gate_relative"]:
        raise ValueError("CONSTITUTIVE_INVARIANTS")
    record=dict(source_sha256=digest(source),contract_sha256=digest(HERE/"local_pin.json"),
                authority="prescribed geometry and engineering conductance",pressure_pa=2e9,
                cells=cells,masses_kg=mass,
                carried_element_kg=[{k:v*m for k,v in cell["elements_kg_per_kg"].items()}
                                    for m,cell in zip(mass,cells,strict=True)],
                interface=dict(face_area_m2=PIN["face_m2"],conductance_W_per_K=conductance,
                               outward_W=[power,-power],net_internal_W=power-power,
                               mass_exchange_kg_s=0.,scope="impermeable test interface"),
                external_heat_sources_W=None,thermal_advance=0,chronology=None,checkpoint_native=None,
                masks=dict(geographic="UNKNOWN",D12="UNBOUND"),uncertainty=None,
                tensor=dict(**q,rate=rate.tolist(),objectivity_error=residual,power_error=dissipation),
                inventory_artifact_sha256=digest(inventory),physical_status="MISSING_RESOLUTION")
    state=state_digest(record)
    packet=out/"candidate.json"
    packet.write_text(json.dumps(record,indent=2,allow_nan=False)+"\n")
    # Store the full inventory artifact as a separate object under the same state.
    import shutil
    stock=out/"inventory.json"
    shutil.copyfile(inventory,stock)
    s=Coordinator(out/"history")
    try:
        files={p.name:{"sha":digest(p)} for p in (packet,stock)}
        with Executor(prepare,2,8,seconds=60) as executor:
            s.ingest(executor,[(state,out,dict(parents=[],files=files,domain="R8_LOCAL_FIXTURE",
                      semantics="stored_exact",canonical_epoch=None,time=None,bbox=None,
                      anchor=None,mask="UNKNOWN",uncertainty=None))],"zlib6")
        s.restore(state,out/"restored")
        if not all(digest(out/"restored"/name)==f["sha"] for name,f in files.items()):
            raise ValueError("RESTORE_PARITY")
    finally:
        s.db.close()
    (out/"receipt.json").write_text(json.dumps(dict(state_id=state,restored=sorted(files),
        physical_resolution="missing_resolution",full_admission=False),indent=2)+"\n")
if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
