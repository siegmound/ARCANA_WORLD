"""Bound the R29 control and its source-pinned annual wrapper to R30 intervals."""
import ast
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from types import SimpleNamespace

from identity import CODE, PARENT, REPO, read, require, sha, write

sys.path.insert(0,str(CODE.parent/"r6_t0_r27"))
from exo_correction import R20, payload
from exo_audit import restart, scalar

SOURCE=PARENT/"work/exo_build_corrected/control"
WRAPPER=R20/"private_runtime/exoplasim-3.4.2/exoplasim/__init__.py"
CONFIG=R20/"exo_native_NEW01/MOST_EXP_crashed"
MANIFEST=REPO.parent/"ARCANA_R6_T0_R20_DELIVERY_NEW01/extracted/R6_T0_P1R20_20261130_NEW01"
PINS=CODE.parent/"r6_t0_r21/exo_contract.json"


def restart_seed(folder):
    return CONFIG/"MOST_REST.00000" if folder is None else folder/"endpoint.bin"


def asset_preflight(plan):
    paths={"binary_sha256":SOURCE/"plasim.x","model_main_sha256":SOURCE/"plasim.f90",
           "calendar_source_sha256":SOURCE/"calmod.f90","wrapper_sha256":WRAPPER}
    assert all(sha(path)==plan[key] for key,path in paths.items())
    pins=read(PINS)
    assert sha(MANIFEST/"MANIFEST.json")==pins["parent_manifest_sha256"]
    assert sha(restart_seed(None))==pins["parent_checkpoint_sha256"]
    payload(CONFIG,MANIFEST,paths["binary_sha256"])
    assert os.access(paths["binary_sha256"],os.X_OK)
    libraries=subprocess.check_output(["ldd",paths["binary_sha256"]],text=True)
    assert "not found" not in libraries
    diag=PARENT/"work/exo_continuous_control/model/plasim_diag"
    prior=diag.read_text()
    assert re.search(r"Timestep\s*:\s*45\.000",prior) and re.search(r"Timesteps per calendar day:\s*32",prior)
    original=(CONFIG/"plasim_namelist").read_text()
    assert re.search(r"N_DAYS_PER_YEAR\s*=\s*360",original)
    initial=restart(restart_seed(None))
    assert scalar(initial,"nstep")==plan["native_start"] and plan["native_start"]%plan["steps_per_year"]==0
    assert [scalar(initial,k) for k in ("nlon","nlat","nlev")]==[64,32,10]
    return {"checkpoint_sha256":sha(restart_seed(None)),"seed_sha256":__import__("hashlib").sha256(initial["seed"]).hexdigest(),
            "clock":[360,45,11520],"source_diag_sha256":sha(diag),"pins_verified":sorted(paths)}


def namelist(raw, values):
    for key,value in values.items():
        raw,n=re.subn(rf"(?im)^[ \t]*{key}[ \t]*=.*$",f" {key} = {value}",raw)
        if not n:
            raw,n=re.subn(r"(?im)^[ \t]*/END\s*$",f" {key} = {value}\n /END\n",raw)
        assert n==1, key
    return raw


def wrapper_run(model,year):
    module=ast.parse(WRAPPER.read_text(),filename=str(WRAPPER))
    candidates=[n for c in module.body if isinstance(c,ast.ClassDef) for n in c.body
                if isinstance(n,ast.FunctionDef) and n.name=="_run"]
    assert len(candidates)==1
    namespace={"os":os,"sys":sys,"subprocess":subprocess}
    exec(compile(ast.Module(body=candidates,type_ignores=[]),str(WRAPPER),"exec"),namespace)
    def abort():
        raise RuntimeError("Pinned native annual wrapper failed")
    state=SimpleNamespace(workdir=str(model),currentyear=year,_exec="",executable="./r30_plasim.x",
                          highcadence={"toggle":False},crashtolerant=False,outputfaulttolerant=False,_crash=abort)
    namespace["_run"](state,years=1,postprocess=False,clean=False)
    assert state.currentyear==year+1
    return model/f"MOST_REST.{year:05d}",model/f"MOST_DIAG.{year:05d}"


def run(case, arm, observed_executable=None):
    plan=require(case.parent,"WP3")["temporal"]
    admitted=read(case.parent/"exo_temporal_preflight/preflight.json")
    assert admitted==asset_preflight(plan)
    prev={"annual2":"annual1","semi2":"semi1","semi3":"semi2","semi4":"semi3"}.get(arm)
    predecessor=case.parent/f"temporal_{prev}" if prev else None
    if arm.startswith("semi"):
        assert read(case.parent/"temporal_annual.json")["verdict"]=="PASS_ANNUAL_TESTED_BOUNDARY"
    if predecessor:
        assert read(predecessor/"RUN_EXIT.json")["exit_code"]==0
    start,stop=plan["windows"][arm]
    initial=restart_seed(predecessor)
    assert scalar(restart(initial),"nstep")==start
    executable=observed_executable or (SOURCE/"plasim.x")
    model=case/"model"
    model.mkdir()
    for path in CONFIG.glob("*namelist"):
        shutil.copyfile(path,model/path.name)
    shutil.copyfile(initial,model/"plasim_restart")
    shutil.copyfile(initial,case/"initial.bin")
    annual=arm.startswith("annual")
    months=(stop-start)//960
    assert months*960==stop-start
    params={"N_RUN_YEARS":months//12,"N_RUN_MONTHS":months%12,"N_RUN_DAYS":0,"N_RUN_STEPS":0,
            "NSTPW":plan["diagnostics"]["period_steps"],"NSTPS":plan["diagnostics"]["period_steps"],
            "NSNAPSHOT":1,"NENERGY":1,"NENER3D":1}
    cfg=model/"plasim_namelist"
    cfg.write_text(namelist(cfg.read_text(),params))
    write(case/"CASE_SPEC.json",{"arm":arm,"native_steps":[start,stop],"calendar_days":360,"timestep_minutes":45,
        "duration_control":"native calendar months","months":months,"wrapper":annual,
        "parent_checkpoint_sha256":sha(initial),"binary_sha256":sha(executable),"namelist_sha256":sha(cfg)})
    if annual:
        (model/"r30_plasim.x").symlink_to(executable)
        endpoint,diag=wrapper_run(model,start//11520)
    else:
        subprocess.run([executable],cwd=model,check=True)
        endpoint,diag=model/"plasim_status",model/"plasim_diag"
    assert not (model/"Abort_Message").exists()
    actual=restart(endpoint)
    assert scalar(actual,"nstep")==stop
    text=diag.read_text()
    assert re.search(r"Timestep\s*:\s*45\.000",text) and re.search(r"Timesteps per calendar day:\s*32",text)
    shutil.copyfile(endpoint,case/"endpoint.bin")


if __name__=="__main__":
    case=Path.cwd()
    if sys.argv[1]=="preflight":
        write(case/"preflight.json",asset_preflight(read(CODE/"contract.json")["temporal"]))
    else:
        run(case,sys.argv[1])
