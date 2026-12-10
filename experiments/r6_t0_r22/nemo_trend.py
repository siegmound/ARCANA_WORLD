"""Supervise the single permitted PAPA diagnostics-only replay."""
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"r6_t0_r20"))
from launch_exo import sha
from supervise import run

def main(e):
    cfg=json.loads((HERE/"nemo_trend_contract.json").read_text())
    old=e.parent/"R6_T0_P1R21_20261209_NEW01"
    private=old/"private_runtime"
    for rel,key in (("nemo/cfgs/PAPA_R21/BLD/bin/nemo.exe","native_binary_sha256"),
                    ("xios2/bin/xios_server.exe","XIOS_binary_sha256")):
        if sha(private/rel)!=cfg[key]:
            raise ValueError(f"NEMO runtime pin drift: {key}")
    state=(REPO.parent/"ARCANA_ASPECT_TOOLS/udocker-state").resolve()
    root=state/"containers/arcana-aspect-v310/ROOT"
    out=e/"nemo_trend"
    cmd=[str(state/"bin/proot-x86_64-4_8_0"),"-r",str(root),"-b","/proc","-b","/dev",
        "-b",f"{private}:/mnt","-b",f"{HERE}:/opt","-b",f"{old/'nemo_run_NEW03'}:/data",
        "-b",f"{out}:/tmp","-w","/tmp","/bin/bash","/opt/nemo_trend.sh"]
    result=run(out,cfg,cmd,{"PROOT_NO_SECCOMP":"1","HOME":"/tmp","TMPDIR":"/tmp"})
    if result["remaining"]:
        raise ValueError("Incomplete cleanup")

if __name__=="__main__":
    main(Path(sys.argv[1]).resolve())
