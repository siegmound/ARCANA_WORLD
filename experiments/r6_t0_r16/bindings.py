"""Bind SOURCE, GSW and static gFlex results through the experimental R6 store."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from arcana_worldsim.r6.consumer import ConsumerStateRequest
from arcana_worldsim.r6.provider_run import Artifact, ExperimentalProviderRun, ParentRequirement, RunSpec
from arcana_worldsim.r6.registry import ProviderDescriptor, ProviderRegistry
from arcana_worldsim.r6.state import AuthorityClass, SpatialSupport, TimeSupport
from arcana_worldsim.r6.store import HistoryStore

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "r6_t0_r12"))
from gravity import sealed

CONTRACT = HERE / "contract.json"
PIN = json.loads(CONTRACT.read_text())


def artifact(path):
    with path.open("rb") as stream:
        return Artifact(path, hashlib.file_digest(stream, "sha256").hexdigest())


def run(out, r11, r12, r13, r15, gsw, surface):
    out.mkdir()
    source = sealed(r15, "slice_bound/slice.json", PIN["R15_manifest"])
    slice_ = json.loads(source.read_text())
    registry = ProviderRegistry()
    store = HistoryStore(out / "history")
    engine = ExperimentalProviderRun(registry, store, "ARCANA_R16_20261130")
    python = Path(sys.executable).resolve()
    time = TimeSupport("T0-210Ma", "ARCANA_T0_CANDIDATE", "SNAPSHOT")
    native = SpatialSupport(slice_["provider"]["native_grid"], tuple(slice_["cells"]), "SOURCE 1 degree with G43 intersections")
    mask = tuple(slice_["exchange"]["height"]["mask"])
    owners = tuple(row["applicability"]["owner"] for row in slice_["states"])
    scripts = {name: HERE / name for name in ("bindings.py", "ocean_inverse.py", "surface_probe.py")}
    base_env = {"PATH": "/usr/bin:/bin", "HOME": str(out), "PYTHONPATH": str(REPO / "src"),
                "PYTHONDONTWRITEBYTECODE": "1", "OPENBLAS_NUM_THREADS": "1",
                "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "LC_ALL": "C.UTF-8"}

    def binding(provider, product, consumer, version, support, mask, owners, units, dataset, adapter,
                *, runtime=python, parents=(), requirements=(), extra=None):
        identities = {key: artifact(path) for key, path in {
            "runtime": runtime, "dataset": dataset, "contract": CONTRACT, "adapter": adapter,
            "python": python, **(extra or {}),
        }.items()}
        row = ProviderDescriptor(provider, product, version,
              {key: dict(units=value, semantic_role=key) for key, value in units.items()},
              support.grid_id, support.native_resolution, "T0 snapshot",
              product, "experimental evidence", identities["dataset"].sha256,
              "R16 frozen inputs", {"consumers": (consumer,), "epochs": ("T0-210Ma",)},
              adapter_id=adapter.stem)
        registry.register(row)
        return RunSpec(provider, product, consumer, time, "T0-210Ma", 0., 0.,
                       support, mask, owners, units, identities, PIN["provider_seconds"], 2000000, parents, requirements)

    def execute(tag, spec, adapter, inputs, validator, extra_path=()):
        return engine.execute(spec, out / tag, lambda result: [str(python), "-s", str(adapter), str(result), *map(str, inputs)],
                              validator, env={**base_env, "PYTHONPATH": ":".join(map(str, (*extra_path, REPO / "src")))})

    source_version = slice_["provider"]["version"]
    replay = scripts["bindings.py"]
    source_spec = binding("SOURCE", "terrain", "gFlex", source_version, native, mask, owners,
                          {"height_m": "m", "area_m2": "m2", "candidate_kg": "kg"}, source, replay)
    source_alias = binding("SOURCE", "conditional_crust_stock", "audit", source_version, native,
                           mask, owners, {"candidate_kg": "kg"}, source, replay)

    def terrain(doc):
        if doc["cells"] != list(native.cell_ids) or doc["negative"] != slice_["negative"]:
            raise ValueError("SOURCE_SLICE_IDENTITY")
        exchange = doc["exchange"]
        result = {}
        for name, field in (("height_m", "height"), ("area_m2", "area"), ("candidate_kg", "conditional_mass")):
            if tuple(exchange[field]["mask"]) != mask:
                raise ValueError("SOURCE_D12_MASK")
            result[name] = exchange[field]["values"]
        return result

    src = execute("source", source_spec, replay, ["replay", source], terrain)
    alias = execute("alias", source_alias, replay, ["replay", source],
                    lambda doc: {"candidate_kg": terrain(doc)["candidate_kg"]})
    cache = execute("cache_should_not_run", source_spec, replay, ["replay", source], terrain)
    invalidated = execute("invalidated", replace(source_spec, max_output_bytes=3000000),
                          replay, ["replay", source], terrain)
    parent = store.read_state(src["state_id"])
    ConsumerStateRequest("gFlex", ("terrain",), time.time_key, "R16 D12 coupon", native.grid_id,
                         native.cell_ids, tuple(source_spec.units), AuthorityClass.FIXTURE_ONLY, "ALLOW_FIXTURE",
                         native.native_resolution, "static balanced-load coupon").validate_inputs([parent])

    wheel = next(gsw.glob("*.whl"))
    surface_wheel = next(surface.glob("gflex-*.whl"))
    route_wheel = next(surface.glob("fastscapelib-*.whl"))
    surface_pin = json.loads((HERE / "surface_runtime.json").read_text())
    gsw_pin = json.loads((HERE.parent / "r6_t0_r15/gsw_contract.json").read_text())
    for path, digest in ((wheel, gsw_pin["wheel_sha256"]), (surface_wheel, surface_pin["gflex"]["sha256"]),
                         (route_wheel, surface_pin["fastscapelib"]["sha256"])):
        Artifact(path, digest).verify()
    names = ("nominal_balanced", "nominal_mantle_sensitive", "refractory_high_balanced",
             "refractory_high_mantle_sensitive", "volatile_low_diluted_balanced", "volatile_low_diluted_mantle_sensitive")
    ocean_support = SpatialSupport("R16_OCEAN_COLUMN_DOSSIERS", names, "SOURCE spherical triangle integration")
    ocean_spec = binding("GSW", "ocean_inverse", "ocean_evidence", "3.6.23",
                         ocean_support, ("KNOWN",) * len(names), ("R13 inventory",) * len(names),
                         {"sea_level_m":"m", "wet_mass_kg":"kg", "wet_volume_m3":"m3", "SA_g_kg":"g/kg",
                          "dry_air_at_sea_Pa":"Pa"}, r13 / "MANIFEST.json", scripts["ocean_inverse.py"],
                         runtime=wheel, extra={"geometry_manifest": r11 / "MANIFEST.json",
                                               "gravity_manifest": r12 / "MANIFEST.json",
                                               "gsw_binary": next((gsw / "install" / "gsw").glob("_gsw_ufuncs*.so")),
                                               "gsw_adapter": HERE.parent / "r6_t0_r15" / "ocean.py"})

    def ocean(doc):
        if doc["GSW_version"] != "3.6.23" or doc["physical_admission"] or tuple(row["case"] for row in doc["cases"]) != names:
            raise ValueError("GSW_OUTPUT_SCOPE")
        levels = [row["spherical"] for row in doc["cases"]]
        if any(row["verdict"] != "PASS_CANDIDATE" for row in levels):
            raise ValueError("GSW_INFEASIBILITY")
        result = {name: [row[name] for row in levels] for name in ocean_spec.units if name != "SA_g_kg"}
        result["SA_g_kg"] = [row["reference_SA_g_kg"] for row in doc["cases"]]
        return result

    gsw_result = execute("gsw", ocean_spec, scripts["ocean_inverse.py"], [r11, r12, r13], ocean, (gsw / "install",))
    flex_spec = binding("gFlex", "static_flexure", "surface_evidence", "1.3.0", native, mask, owners,
                        {"deflection_m": "m", "loads_kg": "kg"}, source, scripts["surface_probe.py"],
                        runtime=surface_wheel, parents=(src["state_id"],),
                        requirements=(ParentRequirement("SOURCE", "terrain", "terrain", source_spec.units,
                                                        native, mask, owners),),
                        extra={"fastscapelib": route_wheel,
                               "gflex_adapter": REPO / "src/arcana_worldsim/r6/gflex_flexure_adapter.py",
                               "fastscape_adapter": REPO / "src/arcana_worldsim/r6/fastscapelib_surface_coupling.py"})

    def flex(doc):
        if (doc["physical_state_updated"] or doc["owners"] != list(owners) or
                doc["mask"] != list(mask) or doc["cells"] != list(native.cell_ids) or
                doc["area_m2"] != list(parent.value["variables"]["area_m2"])):
            raise ValueError("SURFACE_OUTPUT_CONTRACT")
        return {key: doc[key] for key in flex_spec.units}

    gflex_result = execute("flex", flex_spec, scripts["surface_probe.py"], [source], flex, (surface / "install",))
    controls = {}
    with store.read_view() as before:
        view_id = before.view_id
    for tag, spec in {
        "wrong_product": replace(source_spec, product="missing"),
        "wrong_consumer": replace(source_spec, consumer="unbound"),
        "wrong_epoch": replace(source_spec, epoch="late"),
        "future": replace(source_spec, available_at=1.),
        "bad_mask": replace(source_spec, mask=("KNOWN",)),
        "bad_units": replace(source_spec, units={"height_m": "km"}),
        "bad_identity": replace(source_spec, artifacts={**source_spec.artifacts,
                         "runtime": Artifact(python, "0" * 64)}),
        "wrong_parent": replace(flex_spec, parent_state_ids=(gsw_result["state_id"],), time=TimeSupport("wrong", "T0")),
        "output_mask": replace(source_spec, mask=("KNOWN", "KNOWN", "KNOWN")),
        "output_bytes": replace(source_spec, max_output_bytes=20),
    }.items():
        try:
            execute(f"negative_{tag}", spec, replay, ["replay", source], terrain)
        except (KeyError, ValueError) as exc:
            controls[tag] = str(exc)
        else:
            raise ValueError(f"NEGATIVE_ACCEPTED:{tag}")
    try:
        engine.execute(replace(source_spec, seconds=0.05), out / "negative_timeout",
                       lambda _: [str(python), "-c", "import time; time.sleep(2)"], terrain, env=base_env)
    except subprocess.TimeoutExpired:
        controls["timeout"] = "PROCESS_KILLED_NO_PUBLICATION"
    else:
        raise ValueError("NEGATIVE_ACCEPTED:timeout")
    with store.read_view() as after:
        if after.view_id != view_id:
            raise ValueError("NEGATIVE_PUBLISHED")
    if (src["state_id"] == alias["state_id"] or not cache["cache_hit"] or
            invalidated["cache_hit"] or invalidated["cache_key"] == src["cache_key"]):
        raise ValueError("CACHE_OR_PRODUCT_COLLISION")
    if store.read_state(gflex_result["state_id"]).parent_state_ids != (src["state_id"],):
        raise ValueError("SURFACE_LINEAGE")
    (out / "receipt.json").write_text(json.dumps(dict(source=src, alias=alias, cache=cache,
            invalidated=invalidated, gsw=gsw_result, flexure=gflex_result, negative=controls,
            R15_negative=slice_["negative"], final_view=view_id, physical_history_writes=0), indent=2))


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[2] == "replay":
        with Path(sys.argv[1]).open("xb") as output:
            output.write(Path(sys.argv[3]).read_bytes())
    else:
        run(*(Path(arg).resolve() for arg in sys.argv[1:]))
