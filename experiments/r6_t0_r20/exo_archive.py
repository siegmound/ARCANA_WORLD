"""Publish one reproducible external monthly climate result via the R6 provider path."""
import json
from pathlib import Path
import sys

import numpy as np
from arcana_worldsim.r6.identity import content_hash, freeze_json, thaw_json
from arcana_worldsim.r6.provider_run import Artifact, ExperimentalProviderRun, RunSpec, SupervisorBudget
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.registry import ProviderDescriptor, ProviderRegistry
from arcana_worldsim.r6.state import SpatialSupport, TimeSupport
from arcana_worldsim.r6.store import HistoryStore
from exo_fields import UNITS
from launch_exo import sha
from supervise import SUP

def validate(data):
    diagnostics = data["diagnostics"]
    if (diagnostics["calendar"] != "360_day" or diagnostics["month_interval_s"] != 2592000 or
            len(diagnostics["native_steps"]) != 72 or diagnostics["equilibrium"]):
        raise ValueError("Incompatible ExoPlaSim time support")
    for field in data["variables"].values():
        array = np.asarray(field)
        if array.shape != (2048, 12) or not np.isfinite(array).all():
            raise ValueError("Incompatible ExoPlaSim grid/month support")
    return data["variables"]

def main(root, native, archive):
    here = Path(__file__).resolve().parent
    runtime = root / "private_runtime"
    package = runtime / "exoplasim-3.4.2"
    source = runtime / "exoplasim-3.4.2.tar.gz"
    contract = here / "exo_benchmark.json"
    contract_data = json.loads(contract.read_text())
    supervisor = json.loads((native / "RUN_EXIT.json").read_text())
    if supervisor["timeout"] or supervisor["remaining"] or supervisor["resource_abort"]:
        raise ValueError("Bad native ExoPlaSim outcome")
    model = native / "model"
    if supervisor["exit_code"]:
        # Native output completed before the upstream NPZ integrity fallback failed.
        model = native / "MOST_EXP_crashed"
        log = (native / "STDERR.txt").read_text()
        months = [line.split()[2] for line in (model / "MOST_DIAG.00000").read_text().splitlines()
                  if line.startswith("Completed month ")]
        if (supervisor["exit_code"] != 1 or "ncfile[:-3]" not in log or
                months != [f"{i:02d}-0002" for i in range(1, 13)] or
                (model / "Abort_Message").exists() or not (model / "MOST_REST.00000").is_file()):
            raise ValueError("Unadjudicated ExoPlaSim wrapper failure")
    raw = model / "MOST.00000"
    archive.mkdir()
    registry = ProviderRegistry()
    store = HistoryStore(archive / "history")
    engine = ExperimentalProviderRun(registry, store, "ARCANA_R20_EXOPLASIM_EXTERNAL_AQUAPLANET")
    support = SpatialSupport("EXOPLASIM_T21_GAUSSIAN",
        tuple(f"EXO-T21-R{y:02d}-C{x:02d}" for y in range(32) for x in range(64)), "Gaussian 32x64")
    time = TimeSupport("EXO_AQUAPLANET_YEAR_1", "360_day native benchmark", "INTERVAL")
    product, consumer = "external_monthly_climate", "experimental_provider_qualification"
    registry.register(ProviderDescriptor("ExoPlaSim", product, "3.4.2",
        {k: {"units": v, "semantic_role": k} for k,v in UNITS.items()}, support.grid_id, support.native_resolution,
        "MONTHLY", "12 native equal-duration means/sums", "external aquaplanet only", sha(raw), sha(contract),
        {"epochs": (time.time_key,), "consumers": (consumer,)}, adapter_id="R20_EXOPLASIM_MONTHLY"))
    python = Path(sys.executable).resolve()
    adapter = here / "exo_fields.py"
    paths = {"runtime": package / "exoplasim/plasim/run/most_plasim_t21_l10_p1.x",
             "source": source, "dataset": raw, "contract": contract, "native_outcome": native / "RUN_EXIT.json",
             "effective_namelist": model / "plasim_namelist", "planet_namelist": model / "planet_namelist", "native_diag": model / "MOST_DIAG.00000",
             "adapter": adapter, "validator": Path(__file__),
             "supervisor": SUP, "supervisor_runtime": Path("/usr/bin/python3").resolve(), "python": python}
    paths.update({p.stem: p for p in (package / "exoplasim").glob("pyfft*.so")})
    artifacts = {key: Artifact(path, sha(path)) for key,path in paths.items()}
    if artifacts["source"].sha256 != contract_data["source_sha256"]:
        raise ValueError("Unpinned ExoPlaSim source")
    spec = RunSpec("ExoPlaSim", product, consumer, time, time.time_key, 0., 0., support,
        ("KNOWN",)*2048, ("external_aquaplanet",)*2048, UNITS, artifacts, 100, 16000000,
        scientific_configuration={"calendar": "360_day", "month_bounds_s": list(range(0, 31104001, 2592000)),
                                  "mass_energy_water_uncertainty": "UNBOUNDED_WITHOUT_ENDPOINT_STOCKS"},
        supervisor_budget=SupervisorBudget(2147483648, 2147483648, .1))
    result = engine.execute(spec, archive / "adapter",
        lambda target: ["/usr/bin/taskset", "-c", "6", python, "-s", adapter, target, raw], validate,
        env={"PATH": "/usr/bin:/bin", "PYTHONPATH": f"{package}:{runtime / 'deps'}", "LC_ALL": "C.UTF-8",
             "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"})
    report(archive, supervisor["exit_code"], result["state_id"])

def report(archive, native_exit_code, expected_state_id=None):
    store = HistoryStore(archive / "history")
    engine = ExperimentalProviderRun(ProviderRegistry(), store, "ARCANA_R20_EXOPLASIM_EXTERNAL_AQUAPLANET")
    product, time_key = "external_monthly_climate", "EXO_AQUAPLANET_YEAR_1"
    query = HistoryQueryService(store)
    found = query.state_at(history_id=engine.history, branch_id=engine.branch, domain=product, time_key=time_key)
    if found.status != "FOUND":
        raise ValueError("Climate HistoryStore readback")
    state = found.state
    state_id = str(state.state_id)
    if expected_state_id is not None and state_id != expected_state_id:
        raise ValueError("Climate state identity mismatch")
    provenance_id, = state.provenance_ids
    dataset = json.loads((archive / "adapter/result.json").read_text())
    payload = validate(dataset)
    payload_digest = content_hash(payload)
    provenance = store.read_provenance(provenance_id)["attributes"]
    if (payload_digest != provenance["payload_sha256"] or
            payload_digest != content_hash(thaw_json(state.value)["variables"])):
        raise ValueError("Climate archive payload digest mismatch")
    outcome = {"state_id": state_id, "provenance_id": provenance_id, "payload_sha256": payload_digest,
               "cache_key": state.applicability["provider_cache_key"]}
    body = {"result": outcome, "diagnostics": dataset["diagnostics"],
            "lineage": thaw_json(freeze_json(query.lineage(state_id))), "history_id": engine.history,
            "branch_id": engine.branch, "time_key": time_key, "physical_authority": "UNKNOWN",
            "native_wrapper_exit_code": native_exit_code}
    with (archive / "climate.json").open("x") as stream:
        json.dump(body, stream, indent=2, allow_nan=False)
        stream.write("\n")


if __name__ == "__main__":
    if sys.argv[1] == "--report":
        report(Path(sys.argv[2]).resolve(), int(sys.argv[3]))
    else:
        main(*(Path(value).resolve() for value in sys.argv[1:]))
