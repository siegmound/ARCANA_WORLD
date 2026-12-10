"""Compile the native observer in the pinned ASPECT container without modifying it."""
from pathlib import Path
import json
import sys
import subprocess

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"r6_t0_r20"))
from launch_exo import sha
from supervise import run

def main(e,name):
    cfg=json.loads((HERE/"aspect_contract.json").read_text())
    authority=json.loads((e/"authority.json").read_text())
    if authority["B"]!="RATIFIED_CONDITIONAL_MANUFACTURED_QUALIFICATION":
        raise ValueError("ASPECT authorization")
    base=REPO.parent
    state=(base/"ARCANA_ASPECT_TOOLS/udocker-state").resolve()
    root=state/"containers/arcana-aspect-v310/ROOT"
    ev=e.parent
    g45=ev/"R6_G45_DISTRIBUTED_AMR_CBF_20261128_NEW01"
    g46=ev/"R6_G46_CONSTRAINED_GAUGE_DATUM_NEW01"
    for p,key in [(g45/"MANIFEST.json","G45_manifest"),(g46/"MANIFEST.json","G46_manifest"),
                  (g45/"native_runtime/bin/aspect-release","ASPECT_binary")]:
        if sha(p)!=cfg[key]:
            raise ValueError(f"Native pin failure: {key}")
    upstream=root/"home/dealii/aspect"
    head=subprocess.check_output(["git","-C",upstream,"rev-parse","HEAD"],text=True).strip()
    if head!=cfg["ASPECT_commit"]:
        raise ValueError("ASPECT source commit")
    subprocess.run(["sha256sum","--status","-c",ev/"R6_T0_P1R12_G49R5_20261129_NEW01/mpi/runtime.sha"],check=True)
    out=e/name
    argv=[str(state/"bin/proot-x86_64-4_8_0"),"-r",str(root),"-b","/proc","-b","/dev",
          "-b",f"{HERE/'aspect'}:/mnt","-b",f"{out}:/tmp","-w","/tmp","/bin/bash","-ec",
          "cmake -S /mnt -B /tmp/build -DCMAKE_BUILD_TYPE=Release && cmake --build /tmp/build --parallel 1"]
    result=run(out,cfg,argv,{"PROOT_NO_SECCOMP":"1","HOME":"/tmp","TMPDIR":"/tmp"})
    if result["exit_code"] or result["remaining"]:
        raise ValueError("Observer build failed")
    lib=out/"build/libarcana_r22_native.release.so"
    (out/"identity.json").write_text(json.dumps({"contract":sha(HERE/"aspect_contract.json"),"ASPECT":head,
      "observer":sha(HERE/"aspect/observer.cc"),"plugin_binary_sha256":sha(lib)},indent=2))
if __name__=="__main__":
    main(Path(sys.argv[1]).resolve(),sys.argv[2])
