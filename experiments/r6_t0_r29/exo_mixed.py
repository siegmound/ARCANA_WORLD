"""One-step native cold-start and restarted mixed-land/ocean coupon."""
from pathlib import Path
import re
import shutil
import subprocess
import sys

from baseline import HERE,R27,read,sha,write
from exo_restart import SOURCE,R20


def plan(target):
    runtime=SOURCE.parent
    upstream=R20/"private_runtime/exoplasim-3.4.2/exoplasim/plasim/run"
    template=R20/"exo_native_NEW01/MOST_EXP_crashed"
    files={p.name:sha(p) for p in sorted(upstream.glob("N032_surf_*.sra"))}
    if not {"N032_surf_0129.sra","N032_surf_0172.sra"}<=files.keys():
        raise ValueError("Missing pinned T21 land/orography surface fields")
    write(target,{"surface_sha256":files,"namelists_sha256":{p.name:sha(p) for p in sorted(template.glob("*namelist"))},
       "edits":{"NAQUA":"0","SEED":"101,202,303,404,505,606,707,808","N_RUN_YEARS":"0","N_RUN_MONTHS":"0",
                "N_RUN_DAYS":"0","N_RUN_STEPS":"1","NSNAPSHOT":"0"},
       "actual_plan":["cold_prior_control","cold_corrected_traced","resumed_corrected_control","resumed_corrected_traced"],
       "experimental_support":"Native upstream T21 terrestrial land mask on a one-step laboratory fixture. No ARCANA geographical mapping or climate use."})


def run(case, arm):
    config=read(case.parent/"exo_mixed_fixture.json")
    if arm not in config["actual_plan"]:
        raise ValueError("Unratified mixed-mask case")
    if read(case.parent/"baseline.json")["contract_sha256"]!=sha(HERE/"contract.json"):
        raise ValueError("Authority drift")
    upstream=R20/"private_runtime/exoplasim-3.4.2/exoplasim/plasim/run"
    namelist=R20/"exo_native_NEW01/MOST_EXP_crashed"
    model=case/"model"
    model.mkdir()
    for filenames,source in ((config["surface_sha256"],upstream),(config["namelists_sha256"],namelist)):
        for name,digest in filenames.items():
            src=source/name
            if sha(src)!=digest:
                raise ValueError(f"Mixed fixture drift {name}")
            shutil.copyfile(src,model/name)
    nl=model/"plasim_namelist"
    src=nl.read_text()
    for key,value in config["edits"].items():
        src,count=re.subn(rf"(?mi)^\s*{key}\s*=.*$",f" {key} = {value}",src)
        if count==0:
            src=src.replace(" /END",f" {key} = {value}\n /END")
        elif count!=1:
            raise ValueError("Duplicate mixed namelist key")
    nl.write_text(src)
    if arm=="cold_prior_control":
        exe=SOURCE/"plasim.x"
        digest=read(R27/"work/exo_build/build_identity.json")["variants"]["control"]["binary_sha256"]
    else:
        build=case.parent/"exo_build_corrected"
        variant=arm.rsplit("_",1)[1]
        exe=build/variant/"plasim.x"
        digest=read(build/"identity.json")["variants"][variant]["binary_sha256"]
    if sha(exe)!=digest:
        raise ValueError("Mixed runtime drift")
    if arm.startswith("resumed"):
        pred=case.parent/"exo_mixed_cold_corrected_traced"
        if read(pred/"RUN_EXIT.json")["exit_code"]!=0:
            raise ValueError("Mixed cold run did not complete")
        shutil.copyfile(pred/"model/plasim_status",model/"plasim_restart")
    subprocess.run([exe],cwd=model,check=True)
    if (model/"Abort_Message").exists() or not (model/"plasim_status").is_file():
        raise ValueError("Mixed-mask step failed to produce a checkpoint")


if __name__=="__main__":
    if sys.argv[1]=="plan":
        plan(Path(sys.argv[2]))
    else:
        run(Path.cwd(),sys.argv[1])
