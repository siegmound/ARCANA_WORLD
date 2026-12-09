"""Publish audited R21 external diagnostics through the existing R6 provider path."""
import json
from pathlib import Path
import shutil
import sys
import numpy as np

from arcana_worldsim.r6.identity import freeze_json, thaw_json
from arcana_worldsim.r6.provider_run import Artifact, ExperimentalProviderRun, RunSpec, SupervisorBudget
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.registry import ProviderDescriptor, ProviderRegistry
from arcana_worldsim.r6.state import SpatialSupport, TimeSupport
from arcana_worldsim.r6.store import HistoryStore
from exo_products import UNITS as EXO_UNITS
from papa_budget import UNITS as NEMO_UNITS

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r20"))
from launch_exo import sha
from supervise import SUP

def validate(data):
    fields = data["variables"]
    if set(fields) == set(EXO_UNITS):
        assert data["interval_bounds_s"] == [0,432000,864000]
        assert data["wrapper_NPZ"] == "PASS_PINNED_SUFFIX_AND_EXISTING_FILE"
        shape = (2048,2)
    elif set(fields) == set(NEMO_UNITS):
        info = data["diagnostics"]
        assert info["kt"] == 240 and info["window_s"] == 86400 and info["diagnostic_only_restart_exact"]
        assert info["virtual_flux_mode"] == "NATIVE_EMP_PRODUCTS"
        shape = (66,)
    else:
        raise ValueError("Unexpected provider field names")
    if any(np.asarray(val).shape != shape or not np.isfinite(val).all() for val in fields.values()):
        raise ValueError("Provider shape/finiteness")
    return fields

def publish(root, parent):
    py = Path(sys.executable).resolve()
    root.mkdir(exist_ok=True)
    evidence = root.parent
    history = HistoryStore(root/"history")
    registry = ProviderRegistry()
    engine = ExperimentalProviderRun(registry, history, "ARCANA_R21_EXTERNAL_COUPONS")
    plan = [
        {"provider":"ExoPlaSim","version":"3.4.2","product":"10_day_external_atmosphere",
         "support":SpatialSupport("EXO_T21_GAUSSIAN",
            tuple(f"EXO-T21-R{y:02d}-C{x:02d}" for y in range(32) for x in range(64)),"Gaussian 32x64"),
         "time":TimeSupport("R21_EXO_NATIVE_23040_TO_23360","360_day relative time","INTERVAL"),
         "units":EXO_UNITS,"dataset":evidence/"exo_post_NEW01/result.json",
         "contract":HERE/"exo_contract.json","runtime":parent/"private_runtime/exoplasim-3.4.2/exoplasim/plasim/run/most_plasim_t21_l10_p1.x",
         "extras":{"native":evidence/"exo_continue/continuous/model/plasim_output",
                   "budget":evidence/"exo_continue/conservation.json","native_restart":evidence/"exo_continue/continuous/model/plasim_status",
                   "r20_checkpoint":parent/"exo_native_NEW01/MOST_EXP_crashed/MOST_REST.00000","wrapper":HERE/"exo_wrapper.py",
                   "products":HERE/"exo_products.py","audit":HERE/"exo_audit.py"}},
        {"provider":"NEMO Ocean","version":"4.2.0","product":"one_day_external_PAPA",
         "support":SpatialSupport("NEMO_C1D_PAPA_ZPS",tuple(f"PAPA-T-{k+1:02d}" for k in range(66)),"1 wet horizontal cell x 66 wet T levels"),
         "time":TimeSupport("PAPA_20100615_1DAY","noleap native UTC seconds","INTERVAL"),
         "units":NEMO_UNITS,"dataset":evidence/"papa_budget_native_terms.json",
         "contract":HERE/"papa_contract.json","runtime":evidence/"private_runtime/nemo/cfgs/PAPA_R21/BLD/bin/nemo.exe",
         "extras":{"native":evidence/"nemo_run_NEW03/@expname@_@freq@_@startdate@_@enddate@_R21.nc",
                   "native_restart":evidence/"nemo_run_NEW03/C1D_PAPA_00000240_restart.nc",
                   "mesh":evidence/"nemo_run_NEW03/mesh_mask.nc","inputs":evidence/"papa_inputs.json",
                   "gsw":next((evidence/"private_runtime/gsw_wheels").glob("gsw-*.whl")),"audit":HERE/"papa_budget.py"}},
    ]
    outputs = {}
    for case in plan:
        spatial,time,units = [case[k] for k in ("support","time","units")]
        provider, product, dataset = [case[k] for k in ("provider","product","dataset")]
        consumer = "external_qualification"
        registry.register(ProviderDescriptor(provider,product,case["version"],
              {key:{"units":u,"semantic_role":key} for key,u in units.items()},spatial.grid_id,spatial.native_resolution,
              "INTERVAL","External native model diagnostic; retained negative conservation/parity outcomes",
              "FIXTURE_ONLY",sha(dataset),sha(case["contract"]),{"epochs":(time.time_key,),"consumers":(consumer,)},
              adapter_id="R21_external_native_diagnostics"))
        paths = {k:case[k] for k in ("runtime","dataset","contract")} | case["extras"] | {
            "adapter":Path(__file__).resolve(),"validator":Path(__file__).resolve(),"python":py,
            "supervisor":SUP,"supervisor_runtime":Path("/usr/bin/python3").resolve()}
        artifacts = {key:Artifact(path,sha(path)) for key,path in paths.items()}
        count = len(spatial.cell_ids)
        spec = RunSpec(provider,product,consumer,time,time.time_key,0.,0.,spatial,("KNOWN",)*count,
             (provider,)*count,units,artifacts,25,4000000,
             scientific_configuration={"authority":"FIXTURE_ONLY","physical_uncertainty":"UNBOUNDED",
                                       "lineage":list(case["extras"])},
             supervisor_budget=SupervisorBudget(536870912,2147483648,.1))
        result = engine.execute(spec, root/product,
              lambda target:["/usr/bin/taskset","-c","6",py,Path(__file__).resolve(),"--copy",dataset,target],
              validate,env={"PATH":"/usr/bin:/bin","PYTHONPATH":str(HERE.parents[1]/"src"),
                            "PYTHONDONTWRITEBYTECODE":"1","OPENBLAS_NUM_THREADS":"1"})
        query = HistoryQueryService(history)
        found = query.state_at(history_id=engine.history,branch_id=engine.branch,domain=product,time_key=time.time_key)
        if found.status != "FOUND" or str(found.state.state_id) != result["state_id"]:
            raise ValueError("R21 HistoryStore state readback")
        outputs[product] = result | {"time_key":time.time_key,"lineage":thaw_json(freeze_json(query.lineage(result["state_id"])))}
    (root/"publication.json").write_text(json.dumps({"history_id":engine.history,"branch_id":engine.branch,
          "products":outputs},indent=2,allow_nan=False)+"\n")

if __name__ == "__main__":
    if sys.argv[1] == "--copy":
        shutil.copyfile(sys.argv[2],sys.argv[3])
    else:
        publish(*(Path(x).resolve() for x in sys.argv[1:]))
