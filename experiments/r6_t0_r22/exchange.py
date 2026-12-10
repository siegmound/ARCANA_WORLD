"""Publish an equal-and-opposite atmosphere/ocean transfer through existing R6 APIs."""
import json
from pathlib import Path
import sys
import math
from arcana_worldsim.r6.checkpoint import CheckpointEnvelope
from arcana_worldsim.r6.identity import content_hash
from arcana_worldsim.r6.planning import required_dependencies
from arcana_worldsim.r6.provider_run import Artifact,ExperimentalProviderRun,RunSpec,SupervisorBudget
from arcana_worldsim.r6.registry import ProviderDescriptor,ProviderRegistry
from arcana_worldsim.r6.state import SpatialSupport,TimeSupport
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.temporal import EventRecord

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r20"))
from launch_exo import sha
from supervise import SUP

UNITS={"heat_J":"J","water_kg":"kg","east_impulse_Ns":"N s","north_impulse_Ns":"N s"}

def apply(src,side):
    if (src["face_mask"]!="KNOWN_WET" or src["orientation"]!="Atmosphere into ocean" or
        src["area_m2"]<=0 or src["begin_s"]>=src["end_s"] or side not in ("atmosphere","ocean")):
        raise ValueError("Invalid oriented wet interface")
    factor=src["area_m2"]*(src["end_s"]-src["begin_s"])*(-1 if side=="atmosphere" else 1)
    return {"transfer_id":content_hash(src),"side":side,"values":{
        name:[src["fluxes"][key]*factor] for name,key in zip(UNITS,src["fluxes"],strict=True)}}

def validate(row):
    if set(row["values"])!=set(UNITS) or any(len(v)!=1 or not math.isfinite(v[0]) for v in row["values"].values()):
        raise ValueError("Exchange units/coverage")
    return row["values"]

def main(out):
    out.mkdir()
    path=HERE/"exchange_contract.json"
    contract=json.loads(path.read_text())
    transfer=content_hash(contract)
    store=HistoryStore(out/"history")
    registry=ProviderRegistry()
    engine=ExperimentalProviderRun(registry,store,"ARCANA_R22_MANUFACTURED_EXCHANGE")
    config={"scope":"FIXTURE_ONLY","transfer_id":transfer,"interval":[contract["begin_s"],contract["end_s"]]}
    time=TimeSupport("R22_FACE_INTERVAL_0_60","synthetic seconds","INTERVAL")
    spatial=SpatialSupport("R22_NONPHYSICAL_SHARED_FACE",(contract["interface_id"],),"one shared wet face")
    results={}
    ledgers={}
    exe=Path(sys.executable).resolve()
    for side in ("atmosphere","ocean"):
        name=f"{side}_exchange"
        registry.register(ProviderDescriptor("R22 manufactured",name,"1",
           {k:{"units":v,"semantic_role":k} for k,v in UNITS.items()},spatial.grid_id,spatial.native_resolution,
           "INTERVAL","signed integrated flux","FIXTURE_ONLY",sha(path),transfer,
           {"epochs":(time.time_key,),"consumers":("manufactured_exchange",)},adapter_id="r22_exchange"))
        paths={"runtime":exe,"dataset":path,"contract":path,"adapter":Path(__file__),
                "supervisor":SUP,"supervisor_runtime":Path("/usr/bin/python3").resolve()}
        artifacts={k:Artifact(v.resolve(),sha(v)) for k,v in paths.items()}
        spec=RunSpec("R22 manufactured",name,"manufactured_exchange",time,time.time_key,0.,0.,spatial,
            ("KNOWN",),(side,),UNITS,artifacts,20,8000,scientific_configuration=config,
            supervisor_budget=SupervisorBudget(536870912,2147483648,.1))
        results[side]=engine.execute(spec,out/side,lambda target:[exe,Path(__file__),"--emit",path,side,target],
                    validate,env={"PATH":"/usr/bin:/bin","PYTHONPATH":str(HERE.parents[1]/"src"),
                    "PYTHONDONTWRITEBYTECODE":"1","OPENBLAS_NUM_THREADS":"1"})
        ledgers[side]=json.loads((out/side/"result.json").read_text())
    if ({r["transfer_id"] for r in ledgers.values()}!={transfer} or
        any(sum(v["values"][k][0] for v in ledgers.values())!=0 for k in UNITS)):
        raise ValueError("Nonconservative paired exchange")
    ids=tuple(v["state_id"] for v in results.values())
    checkpoint=CheckpointEnvelope.create(history_id=engine.history,branch_id=engine.branch,time_key=time.time_key,
      restart_state_ids=ids,retained_history_state_ids=ids,runtime_identity={"provider":"R22 manufactured"},
      configuration=config,seed_lineage={},upstream_dependency_ids=ids,
      authority_input_refs=(sha(path),),restart_compatibility={"scope":"EXPERIMENTAL_LEDGER_ONLY"})
    checkpoint_id=store.append_checkpoint(checkpoint)
    assert store.read_checkpoint(checkpoint_id)["checkpoint_id"]==checkpoint_id
    event=EventRecord.create(history_id=engine.history,branch_id=engine.branch,time_key="R22_FACE_CHANGED_AFTER_60",
         domain_ids=("climate","hydrology_freshwater"),state_ids=ids,
         details={"previous_transfer_invalid_after_s":60,"previous_checkpoint":checkpoint_id,"fixture_only":True})
    store.append_transaction([event])
    mutated={**contract,"end_s":61}
    assert content_hash(mutated)!=transfer
    (out/"report.json").write_text(json.dumps({"transfer":transfer,"checkpoint":checkpoint_id,
        "invalidation_event":event.record_id,"ledgers":ledgers,"states":results,
        "dependencies":required_dependencies(["climate","hydrology_freshwater"]).to_dict(),
        "native_simulations":0,"production_authorized":False},indent=2,allow_nan=False))

if __name__=="__main__":
    if sys.argv[1]=="--emit":
        p,side,out=sys.argv[2:]
        Path(out).write_text(json.dumps(apply(json.loads(Path(p).read_text()),side)))
    else:
        main(Path(sys.argv[1]).resolve())
