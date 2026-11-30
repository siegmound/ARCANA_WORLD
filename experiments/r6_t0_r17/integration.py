"""Exercise the R6 provider path and query a copy of the sealed R16 store."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from threading import Barrier

from arcana_worldsim.r6.hierarchical_refinement import refinement_request_id
from arcana_worldsim.r6.identity import freeze_json, thaw_json
from arcana_worldsim.r6.planning import required_dependencies
from arcana_worldsim.r6.provider_run import (
    Artifact, ExperimentalProviderRun, ParentRequirement, RunSpec, SupervisorBudget,
)
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.registry import ProviderDescriptor, ProviderRegistry
from arcana_worldsim.r6.state import SpatialSupport, TimeSupport
from arcana_worldsim.r6.store import HistoryStore, ImmutableRecordConflict

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "r6_t0_r12"))
from gravity import sealed

PIN = json.loads((HERE / "provider_contract.json").read_text())
R15_HASH = "010f688011bc29c6e38e2d1dcc7668dc39aecf02b98c9df9ba8daa127c275086"
CO2 = REPO / "R5_17_B7_A3F2_P7C_CO2_SNAPSHOT_BINDING.csv"
CO2_BINDING = REPO / "R5_17_B7_A3F2_P7C_PALEO_CO2_AUTHORITY_BINDING.json"
PYTHON = Path(sys.executable).resolve()
ADAPTER = HERE / "providers.py"
RUN = PIN["run"]
BUDGET = SupervisorBudget(RUN["aggregate_pss_bytes"], RUN["host_available_floor_bytes"], RUN["sample_interval_s"])
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "PYTHONDONTWRITEBYTECODE": "1",
       "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1"}


def artifact(path):
    with path.open("rb") as stream:
        return Artifact(path, hashlib.file_digest(stream, "sha256").hexdigest())


def copy_sealed_history(r16, out):
    manifest = json.loads((r16 / "MANIFEST.json").read_text())
    prefix = "bindings_final/history/"
    for name in manifest["files"]:
        if name.startswith(prefix):
            path = sealed(r16, name, PIN["R16_manifest"])
            target = out / name.removeprefix(prefix)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)


def co2_values(raw):
    if raw["forcing_future_ARCANA"] or raw["basis"] != "EXTERNAL_HISTORICAL_ANALOG":
        raise ValueError("CO2_SCOPE")
    return {"co2_ppm": raw["co2_ppm"]}


def second_validator(raw):
    return co2_values(raw)


def route_values(raw):
    if raw["version"] != "0.3.0" or raw["source_mask"] != ["KNOWN", "KNOWN", "UNKNOWN"]:
        raise ValueError("ROUTING_CONTRACT")
    return {name: raw[name] for name in ("next_raster_node", "basin_outlet_node")}


def run(out, r15, r16, surface):
    out.mkdir()
    old = json.loads(sealed(r16, "bindings_final/receipt.json", PIN["R16_manifest"]).read_text())
    copy_sealed_history(r16, out / "history")
    store = HistoryStore(out / "history")
    registry = ProviderRegistry()
    engine = ExperimentalProviderRun(registry, store, PIN["archives"]["campaign"])
    source = store.read_state(old["source"]["state_id"])
    source_receipt = store.read_provenance(source.provenance_ids[0])["attributes"]["binding"]
    supra = HERE.parent / "r6_thermo_provider_pilot_v1/arcana_hpc_supervisor.py"
    dependencies = {k: artifact(p) for k, p in {
        "adapter": ADAPTER, "python": PYTHON, "validator": Path(__file__).resolve(),
        "orchestrator": REPO / "src/arcana_worldsim/r6/provider_run.py",
        "supervisor": supra, "supervisor_runtime": Path("/usr/bin/python3").resolve(),
    }.items()}

    def spec(provider, product, consumer, version, scope, time, units, dataset, runtime,
             config, mask, owners, parent=(), needs=(), extra=None):
        identities = {**dependencies, "dataset": dataset, "runtime": runtime,
                      "contract": artifact(HERE / "provider_contract.json"), **(extra or {})}
        registry.register(ProviderDescriptor(provider, product, version,
            {name: {"units": unit, "semantic_role": name} for name, unit in units.items()},
            scope.grid_id, scope.native_resolution, time.support_kind, product, "experimental evidence",
            dataset.sha256, identities["contract"].sha256,
            {"consumers": (consumer,), "epochs": (time.time_key,)}, adapter_id=ADAPTER.stem))
        return RunSpec(provider, product, consumer, time, time.time_key, 0., 0., scope, mask, owners,
            units, identities, RUN["seconds"], RUN["output_bytes"], parent, needs, config,
            supervisor_budget=BUDGET)

    def execute(name, binding, command, validator, env=ENV):
        return engine.execute(binding, out / name, command, validator, env=env)

    slice_ = sealed(r15, "slice_bound/slice.json", R15_HASH)
    wheel = next(surface.glob("fastscapelib-*.whl"))
    pin = json.loads((HERE.parent / "r6_t0_r16/surface_runtime.json").read_text())["fastscapelib"]
    runtime = Artifact(wheel, pin["sha256"])
    owners = tuple(source_receipt["owners"])
    mask = tuple(source_receipt["mask"])
    parent_req = ParentRequirement("SOURCE", "terrain", "terrain", source_receipt["units"],
                                  source.spatial_support, mask, owners)
    route = spec("Fastscapelib", "drainage_topology", "surface_query", pin["version"],
                source.spatial_support, source.time_support,
                {"next_raster_node":"index", "basin_outlet_node":"index"}, artifact(slice_), runtime,
                PIN["routing"], mask, owners, (str(source.state_id),), (parent_req,),
                extra={"extension": artifact(next((surface / "install").rglob("_fastscapelib*.so"))),
                       "numpy": artifact(Path(__import__("numpy").__file__).resolve())})
    route_command = lambda output: [PYTHON, "-s", ADAPTER, output, "route", slice_]
    route_result = execute("routing", route, route_command, route_values,
                           {**ENV, "PYTHONPATH": str(surface / "install")})

    age = PIN["climate"]["age_ka"]
    authority = json.loads(CO2_BINDING.read_text())
    canonical_csv = out / "P7C_checkpoint_table.csv"
    canonical_csv.write_bytes(CO2.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
    dataset = Artifact(canonical_csv, authority["snapshot_binding"]["csv_sha256"])
    dataset.verify()
    epoch = TimeSupport(f"{age}ka", "P7C_ARCANA_CHECKPOINT_TO_EXTERNAL_BP", "SNAPSHOT")
    climate = spec("P7C_NOAA", "co2_analog", "biome4_preflight", "noaa-icecore-17975",
                   SpatialSupport("P7C_GLOBAL_SCALAR", ("global",), "global atmosphere"), epoch,
                   {"co2_ppm":"ppm"}, dataset, artifact(PYTHON), PIN["climate"], ("KNOWN",), ("P7C",),
                   extra={"authority": artifact(CO2_BINDING),
                          "biome4_contract": artifact(REPO / "R6_BIOME4_PRODUCTION_INPUT_CONTRACT.json")})

    def co2_command(output, age_argument=age):
        return [PYTHON, "-s", ADAPTER, output, "co2", canonical_csv, str(age_argument)]

    climate_result = execute("climate", climate, co2_command, co2_values)
    cache = execute("cache", climate, co2_command, co2_values)
    if not cache["cache_hit"] or cache["state_id"] != climate_result["state_id"] or (out / "cache").exists():
        raise ValueError("CACHE_EXPECTED")
    variations = {
        "configuration": execute("change_config", replace(climate, scientific_configuration={"age_ka": age}), co2_command, co2_values),
        "args": execute("change_args", climate, lambda p: co2_command(p, f"{age}.0"), co2_values),
        "env": execute("change_env", climate, co2_command, co2_values, {**ENV, "OMP_NUM_THREADS": "2"}),
        "validator": execute("change_validator", climate, co2_command, second_validator),
        "seed": execute("change_seed", replace(climate, seed=42), co2_command, co2_values),
        "dependency": execute("change_dependency", replace(climate, artifacts={**climate.artifacts,
                           "audit_reference": artifact(HERE / "solver_contract.json")}), co2_command, co2_values),
    }
    if any(row["cache_hit"] for row in variations.values()) or len({v["cache_key"] for v in variations.values()}) != len(variations):
        raise ValueError("CACHE_FALSE_HIT")

    negatives = {}
    with store.read_view() as view:
        before = view.view_id
    for label, binding in {
        "wrong_product": replace(route, parent_state_ids=(old["alias"]["state_id"],)),
        "wrong_owner": replace(route, parent_requirements=(replace(parent_req, owners=("x", "x", "x")),)),
        "wrong_units": replace(route, parent_requirements=(replace(parent_req, units={"height_m":"km"}),)),
        "wrong_semantics": replace(route, parent_requirements=(replace(parent_req, semantics="different"),)),
        "missing_requirements": replace(route, parent_requirements=()),
    }.items():
        try:
            execute(label, binding, route_command, route_values)
        except ValueError as error:
            negatives[label] = str(error)
        else:
            raise ValueError(f"PARENT_NEGATIVE_ACCEPTED:{label}")

    def sleepy(output):
        return [PYTHON, "-c", "import subprocess,time; subprocess.Popen(['/usr/bin/sleep','10'],start_new_session=True); time.sleep(10)"]

    try:
        execute("timeout", replace(climate, seconds=.3), sleepy, co2_values)
    except subprocess.TimeoutExpired:
        receipt = json.loads((out / "timeout/RUN_EXIT.json").read_text())
        if receipt["remaining"] or not receipt["cleanup"]["signals"]:
            raise ValueError("SUPERVISOR_TIMEOUT_CLEANUP")
        negatives["timeout"] = "DESCENDANTS_CLEANED"
    else:
        raise ValueError("TIMEOUT_ACCEPTED")
    try:
        execute("pss_limit", replace(climate, supervisor_budget=replace(BUDGET, aggregate_pss_bytes=1024)),
                sleepy, co2_values)
    except ValueError as error:
        receipt = json.loads((out / "pss_limit/RUN_EXIT.json").read_text())
        if receipt["resource_abort"] != "PSS_BUDGET" or receipt["remaining"]:
            raise ValueError("SUPERVISOR_RESOURCE_CLEANUP") from error
        negatives["pss_limit"] = "PSS_BUDGET_DESCENDANTS_CLEANED"
    else:
        raise ValueError("PSS_BUDGET_ACCEPTED")
    with store.read_view() as view:
        if view.view_id != before:
            raise ValueError("REJECTED_STATES_PUBLISHED")

    sync = Barrier(2)

    def concurrent_validator(raw):
        sync.wait(timeout=20)
        return co2_values(raw)

    def publish(i):
        try:
            return execute(f"concurrent_{i}", replace(climate, seed=100+i), co2_command, concurrent_validator)
        except ImmutableRecordConflict as error:
            return {"conflict": str(error)}

    with ThreadPoolExecutor(max_workers=2) as pool:
        receipts = list(pool.map(publish, range(2)))
    if len([row for row in receipts if "conflict" in row]) != 1:
        raise ValueError("EXPECTED_ONE_CONCURRENT_CONFLICT")
    query = query_and_plan(store, old, route_result, climate_result)
    receipt = dict(legacy_view=old["final_view"], route=route_result, climate=climate_result, cache=cache,
                   variations=variations, negatives=negatives, concurrent=receipts, query_and_plan=query)
    with store.read_view() as view:
        before_ids = set(view.records["states"])
        expected = {value["state_id"] for value in [route_result, climate_result, *variations.values(), *receipts]
                    if "state_id" in value}
        expected |= {old[key]["state_id"] for key in ("source", "alias", "invalidated", "gsw", "flexure")}
        if before_ids != expected or len(view.records["provenance"]) != len(before_ids):
            raise ValueError("PARTIAL_PUBLICATION")
        receipt["final_view"] = view.view_id
    (out / "result.json").write_text(json.dumps(thaw_json(freeze_json(receipt)), indent=2, allow_nan=False) + "\n")


def query_and_plan(store, old, routing, climate):
    service = HistoryQueryService(store)
    provider = store.read_state(routing["state_id"])
    selector = {"history_id": provider.history_id, "branch_id": provider.branch_id,
                "time_key": provider.time_support.time_key}
    cells = provider.spatial_support.cell_ids
    domains = ("terrain", "conditional_crust_stock", "static_flexure", "drainage_topology")
    with store.read_view():
        results = {}
        for domain in domains:
            result = service.state_at(**selector, domain=domain, cell_id=cells[0])
            results[domain] = {"status": result.status,
                "resolution": service.available_resolution(**selector, domain=domain, region_cell_ids=cells[:2]),
                "candidates": [str(row.state_id) for row in service.search(**selector, domain=domain, cell_id=cells[0])]}
        if results["terrain"]["status"] != "CONFLICT" or any(results[d]["status"] != "FOUND" for d in domains[1:]):
            raise ValueError("MULTIDOMAIN_QUERY_DISPOSITION")
        exact = {key: thaw_json(service.lineage(item["state_id"])) for key, item in
                 {"terrain": old["source"], "drainage": routing, "ocean": old["gsw"], "CO2": climate}.items()}
        context = PIN["archives"]["region"]
        request = refinement_request_id(parent_cell_ids=cells[:2], subdivision_factor=2, request_scope=context)
        cone = required_dependencies(("hydrology_freshwater", "parent_material_soil", "physical_world"),
                    region=context, time_interval=(selector["time_key"], selector["time_key"]),
                    refinement_mode="SELECTIVE_REFINEMENT")
        checkpoints = [str(item.checkpoint_id) for item in store.checkpoints()
                       if item.history_id == provider.history_id and item.branch_id == provider.branch_id
                       and item.time_key == selector["time_key"]]
        candidates = service.refinement_candidates(history_id=provider.history_id, branch_id=provider.branch_id,
                                                   region_id=context)
    return dict(region=context, epoch=selector["time_key"], cells=list(cells),
                exact_retrieval=results, lineage=exact, request_id=request, subdivision_factor=2,
                causal_cone=cone.to_dict(), applicable_checkpoints=checkpoints, recorded_refinements=list(candidates),
                request_status="BLOCKED_NO_QUALIFIED_CHECKPOINT", interpolation="NOT_REQUESTED",
                new_simulation="NOT_AUTHORIZED")


if __name__ == "__main__":
    run(*(Path(arg).resolve() for arg in sys.argv[1:]))
