"""Checkpoint and replay the deterministic R17 routing coupon."""
from dataclasses import asdict, replace
import json
import math
from pathlib import Path
import shutil
import sys

import numpy as np

from arcana_worldsim.r6.checkpoint import CheckpointEnvelope, RefinementBranchEnvelope
from arcana_worldsim.r6.hierarchical_refinement import subdivide_parent_cells
from arcana_worldsim.r6.identity import content_hash, freeze_json, thaw_json
from arcana_worldsim.r6.planning import required_dependencies
from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.provider_run import Artifact, ExperimentalProviderRun, RunSpec, SupervisorBudget
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.registry import ProviderDescriptor, ProviderRegistry
from arcana_worldsim.r6.replay import ReplayExecutionOutput, ReplayInputError, ReplayRecipe, execute_replay, validate_replay_inputs
from arcana_worldsim.r6.state import AuthorityClass, DomainStateEnvelope, SupportClass
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.temporal import RefinementAnchor

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent/"r6_t0_r12"))
from gravity import digest, load, sealed

R15 = "010f688011bc29c6e38e2d1dcc7668dc39aecf02b98c9df9ba8daa127c275086"
R17 = "09477d2f948da03083306686f5422a0ec572886399444274116f67aca86a13f6"
BUDGET = SupervisorBudget(536870912, 2147483648, .05)
CONFIG = HERE.parent/"r6_t0_r17/provider_contract.json"


def copy_history(root, dest):
    prefix = "provider_runs/history/"
    for name in load(root/"MANIFEST.json")["files"]:
        if name.startswith(prefix):
            target = dest/name.removeprefix(prefix)
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(sealed(root,name,R17), target)


def route_values(doc):
    if doc["version"] != "0.3.0" or doc["elevation_edited_in_parent"] or doc["source_mask"][-1] != "UNKNOWN":
        raise ValueError("ROUTING_SCOPE")
    return {key: doc[key] for key in ("next_raster_node","basin_outlet_node")}


def recipe_for(checkpoint, expected, **change):
    fields = dict(history_id=expected.history_id, branch_id=expected.branch_id,
        base_checkpoint_id=str(checkpoint.checkpoint_id), runtime_identity=thaw_json(checkpoint.runtime_identity),
        configuration_sha256=checkpoint.configuration_sha256, seed_lineage=thaw_json(checkpoint.seed_lineage),
        forcing_ids=(), upstream_dependency_ids=checkpoint.upstream_dependency_ids,
        expected_output_state_id=str(expected.state_id), model_adapter_id="Fastscapelib-PFlood-SingleFlowRouter")
    return ReplayRecipe.create(**(fields | change))


def run(out,r15,r17,runtime):
    out.mkdir()
    copy_history(r17, out/"history")
    store = HistoryStore(out/"history")
    parent_receipt = load(sealed(r17,"provider_runs/result.json",R17))
    expected = store.read_state(parent_receipt["route"]["state_id"])
    source = store.read_state(expected.parent_state_ids[0])
    prior = store.read_provenance(expected.provenance_ids[0])["attributes"]
    initial_file = sealed(r15,"slice_bound/slice.json",R15)
    initial = load(initial_file)
    fixture = dict(cells=initial["cells"], exchange={k:initial["exchange"][k] for k in ("height","area")},
                   states=[{"applicability":{"owner":row["applicability"]["owner"]}} for row in initial["states"]])
    adapter = HERE.parent/"r6_t0_r17/providers.py"
    python = Path(sys.executable).resolve()
    wheel = next(runtime.glob("fastscapelib-*.whl"))
    extension = next((runtime/"install").glob("_fastscapelib*.so"))
    supervisor=HERE.parent/"r6_thermo_provider_pilot_v1/arcana_hpc_supervisor.py"
    supervisor_python=Path("/usr/bin/python3").resolve()
    numpy_root=Path(np.__file__).resolve().parent
    runtime_files={"adapter":adapter,"contract":CONFIG,"python":python,"runtime":wheel,
                   "extension":extension,"numpy":numpy_root/"__init__.py",
                   "supervisor":supervisor,"supervisor_runtime":supervisor_python}
    pinned={k:prior["binding"]["artifacts"][k] for k in runtime_files}
    native_numpy=next(numpy_root.rglob("_multiarray_umath*.so"))
    runtime_files["numpy_native"]=native_numpy
    pinned["numpy_native"]=digest(native_numpy)
    for key,path in runtime_files.items():
        Artifact(path,pinned[key]).verify()
    configuration = load(CONFIG)["routing"]
    provenance = ProvenanceRecord.create(activity="R18_MANUFACTURED_ROUTING_CHECKPOINT_INPUT",
        input_refs=(digest(initial_file), digest(CONFIG)), source_refs=(str(source.state_id),),
        parent_provenance_ids=source.provenance_ids,
        attributes={"input_fixture_sha256":content_hash(fixture),"routing_support":"D12","physical":False})
    restart = DomainStateEnvelope.create(history_id=expected.history_id,branch_id=expected.branch_id,
        domain="routing_fixture_input", time_support=expected.time_support,spatial_support=expected.spatial_support,
        authority_class=AuthorityClass.FIXTURE_ONLY,support_class=SupportClass.FIXTURE_ONLY,value=fixture,
        provenance_ids=(str(provenance.record_id),),parent_state_ids=(str(source.state_id),),
        applicability={"canonical":False,"purpose":"static deterministic replay"})
    cfg = {"routing":configuration,"support":expected.spatial_support.to_dict(),
           "time":expected.time_support.to_dict(),"mask":list(expected.applicability["mask"]),
           "supervisor_budget":asdict(BUDGET)}
    conditions = {"mode":"STATIC_MANUFACTURED_REPLAY","physical_restart":False,
                  "restore_at":expected.time_support.time_key}
    seed = {"deterministic":True,"rng_required":False}
    checkpoint = CheckpointEnvelope.create(history_id=expected.history_id,branch_id=expected.branch_id,
        time_key=expected.time_support.time_key,restart_state_ids=(str(restart.state_id),),
        retained_history_state_ids=(str(expected.state_id),),runtime_identity=pinned,configuration=cfg,
        seed_lineage=seed,upstream_dependency_ids=(str(source.state_id),),
        provider_manifest_refs=(R17, pinned["runtime"]),authority_input_refs=(digest(initial_file),),
        engine_versions={"Fastscapelib":"0.3.0","SOURCE":initial["provider"]["version"],"numpy":np.__version__},
        output_manifest={"raw_sha256":prior["raw_sha256"],"result_state_id":str(expected.state_id)},
        restart_compatibility=conditions)
    recipe = recipe_for(checkpoint,expected)
    store.append_transaction([provenance,restart,checkpoint,recipe])
    restored = CheckpointEnvelope.from_dict(HistoryStore(out/"history").read_checkpoint(str(checkpoint.checkpoint_id)))
    exact = restored.to_dict() == checkpoint.to_dict() and restored.compatible_with(runtime_identity=pinned,
        configuration_sha256=content_hash(cfg),seed_lineage=seed,required_dependencies=(str(source.state_id),),
        restart_compatibility=conditions)
    if not exact:
        raise ValueError("CHECKPOINT_EXACT_RECOVERY")

    def adapter_runner(_recipe, inputs):
        resolved = inputs.base_states[0]
        if content_hash(thaw_json(resolved.value)) != content_hash(fixture):
            raise ValueError("RESTORED_FIXTURE_IDENTITY")
        dataset = out/"restored_fixture.json"
        dataset.write_text(json.dumps(thaw_json(resolved.value),ensure_ascii=False,indent=2)+"\n")
        scratch = HistoryStore(out/"adapter_history")
        registry = ProviderRegistry()
        product = "drainage_topology"
        scope = resolved.spatial_support
        units = {"next_raster_node":"index","basin_outlet_node":"index"}
        epoch = resolved.time_support.time_key
        registry.register(ProviderDescriptor("Fastscapelib", product, "0.3.0",
            {name:{"units":unit,"semantic_role":name} for name,unit in units.items()},
            scope.grid_id,scope.native_resolution,"SNAPSHOT",product,"manufactured evidence",
            digest(dataset),str(checkpoint.checkpoint_id),{"consumers":("checkpoint_replay",),"epochs":(epoch,)},
            adapter_id="r17_route"))
        artifacts = {k:Artifact(path,pinned[k]) for k,path in runtime_files.items()}
        for name,path in {"dataset":dataset,"validator":Path(__file__).resolve()}.items():
            artifacts[name] = Artifact(path,digest(path))
        spec = RunSpec("Fastscapelib",product,"checkpoint_replay",resolved.time_support,epoch,0.,0.,scope,
            tuple(expected.applicability["mask"]),tuple(expected.applicability["owners"]),units,artifacts,
            30,1000000,scientific_configuration=configuration,supervisor_budget=BUDGET)
        receipt = ExperimentalProviderRun(registry,scratch,"R18_CHECKPOINT_REPLAY").execute(spec,out/"adapter_run",
            lambda target:[python,"-s",adapter,target,"route",dataset],route_values,
            env={"PATH":"/usr/bin:/bin","PYTHONPATH":str(runtime/"install"),"LC_ALL":"C.UTF-8",
                 "PYTHONDONTWRITEBYTECODE":"1","OPENBLAS_NUM_THREADS":"1","OMP_NUM_THREADS":"1"})
        if digest(out/"adapter_run/result.json") != prior["raw_sha256"]:
            raise ValueError("REPLAY_PROVIDER_RAW_DIFFERS")
        produced = scratch.read_state(receipt["state_id"])
        # Preserve the expected state's archived identity fields and regenerate its value.
        replayed = DomainStateEnvelope.create(history_id=expected.history_id,branch_id=expected.branch_id,
            domain=expected.domain,time_support=expected.time_support,spatial_support=expected.spatial_support,
            support_class=expected.support_class,authority_class=expected.authority_class,
            value=thaw_json(produced.value),uncertainty=expected.uncertainty,provenance_ids=expected.provenance_ids,
            parent_state_ids=expected.parent_state_ids,model_derived=expected.model_derived,
            applicability=expected.applicability)
        return ReplayExecutionOutput(replayed)

    replay = execute_replay(store, recipe, adapter_runner)
    if replay.status != "VERIFIED":
        raise ValueError("CHECKPOINT_REPLAY_MISMATCH")
    negatives = {}
    for key, fields in {"runtime":{"runtime_identity":{"different":"runtime"}},
        "seed":{"seed_lineage":{"deterministic":False}}, "dependency":{"upstream_dependency_ids":()}}.items():
        try:
            validate_replay_inputs(store,recipe_for(restored,expected,**fields))
        except ReplayInputError as exc:
            negatives[key] = str(exc)
        else:
            raise ValueError("INVALID_REPLAY_ACCEPTED")

    region = "R18 D12 routing coupon"
    parents = expected.spatial_support.cell_ids[:2]
    children = subdivide_parent_cells(parent_cell_ids=parents,subdivision_factor=2,request_scope=region)
    def solid_angle(s,n,w,e):
        s,n,w,e = map(math.radians,(s,n,w,e))
        return (math.sin(n)-math.sin(s))*(e-w)
    errors = {}
    for parent in parents:
        group = [c for c in children if c.parent_cell_id == parent]
        area = sum(solid_angle(c.south_deg,c.north_deg,c.west_deg,c.east_deg) for c in group)
        box = solid_angle(min(c.south_deg for c in group),max(c.north_deg for c in group),
                          min(c.west_deg for c in group),max(c.east_deg for c in group))
        errors[parent] = abs(area-box)/box
    if len({c.cell_id for c in children}) != 8 or max(errors.values()) > 1e-12:
        raise ValueError("REFINEMENT_SUPPORT")
    scope = dict(history_id=expected.history_id,branch_id=expected.branch_id,time_key=checkpoint.time_key)
    anchor = RefinementAnchor.create(**scope,domain_ids=(expected.domain,),state_ids=(str(expected.state_id),),
       validation_status="VALIDATED",details={"region_id":region,"checkpoint_id":str(restored.checkpoint_id),
       "mode":"GEOMETRY_ONLY","canonical":False})
    plan = RefinementBranchEnvelope.create(history_id=expected.history_id,parent_branch_id=expected.branch_id,
       base_history_id=expected.history_id,refinement_anchor_id=anchor.record_id,region_id=region,
       time_interval=(checkpoint.time_key,)*2,requested_domains=(expected.domain,),requested_resolution="0.5 degrees",
       parent_boundary_conditions={"checkpoint_id":str(restored.checkpoint_id),"physical_boundary":"UNKNOWN"},
       validation_status="NOT_VALIDATED")
    store.append_transaction([anchor,plan])
    candidate = HistoryQueryService(store).refinement_candidates(history_id=expected.history_id,
         branch_id=expected.branch_id,region_id=region)
    causal = required_dependencies(("hydrology_freshwater",),region=region,time_interval=(checkpoint.time_key,)*2,
                                  refinement_mode="SELECTIVE_REFINEMENT")
    result = dict(checkpoint=restored.to_dict(),exact_recovery=exact,replay=asdict(replay), negatives=negatives,
        archived_output_sha256=prior["raw_sha256"], refinement=dict(request_id=children[0].request_id,
        children=[c.to_dict() for c in children],area_error=errors,cone=causal.to_dict(),candidates=candidate,
        verdict="PASS_GEOMETRY_PLAN_ONLY", generated_child_states=0), interpolation=False,physical_restart=False,
        integration=False)
    (out/"result.json").write_text(json.dumps(thaw_json(freeze_json(result)),indent=2)+"\n")


if __name__=="__main__":
    run(*(Path(x).resolve() for x in sys.argv[1:]))
