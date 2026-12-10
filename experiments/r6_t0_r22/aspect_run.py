"""Run a bounded read-only native Stokes observer after the pinned build."""
import json
from pathlib import Path
import shutil
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r20"))
from launch_exo import sha
from supervise import run

def main(e,name,build,amr=0):
    from bind import bind
    if bind(HERE.parents[2]) != json.loads((e/"authority.json").read_text()):
        raise ValueError("ASPECT authorization evidence changed")
    if amr:
        raise ValueError("Small AMR is gated by a separate accepted uniform original-equation audit")
    cfg=json.loads((HERE/"aspect_contract.json").read_text())
    g45=e.parent/"R6_G45_DISTRIBUTED_AMR_CBF_20261128_NEW01"
    g46=e.parent/"R6_G46_CONSTRAINED_GAUGE_DATUM_NEW01"
    source=g46/"analytic_l2_a1_p1_control_NEW01"
    manifest=json.loads((g46/"MANIFEST.json").read_text())["files"]
    stage=e/(name+"_inputs")
    stage.mkdir()
    plugin=e/build/"build/libarcana_r22_native.release.so"
    identity=json.loads((e/build/"identity.json").read_text())
    if sha(plugin)!=identity["plugin_binary_sha256"] or sha(HERE/"aspect_contract.json")!=identity["contract"]:
        raise ValueError("Observer build identity")
    shutil.copyfile(plugin,stage/plugin.name)
    files=["input.prm","libhollow_sphere.release.so","libarcana_g45.release.so","libarcana_g46.release.so"]
    for file in files:
        p=source/file
        if sha(p)!=manifest[str(p.relative_to(g46))]:
            raise ValueError(f"G46 template digest: {file}")
        if file.endswith(".so"):
            shutil.copyfile(p,stage/file)
    inp=(source/"input.prm").read_text()
    inp=inp.replace("subsection Stokes solver parameters","subsection Stokes solver parameters\n    set Stokes solver type = block AMG",1)
    inp=inp.replace("./libarcana_g46.so","./libarcana_g46.so, ./libarcana_r22_native.so")
    inp=inp.replace("Initial adaptive refinement        = 1",f"Initial adaptive refinement        = {amr}")
    inp=inp.replace("Initial global refinement          = 2","Initial global refinement          = 1")
    (stage/"input.prm").write_text(inp)
    rt=g45/"native_runtime"
    exe=rt/"bin/aspect-release"
    if sha(exe)!=cfg["ASPECT_binary"]:
        raise ValueError("Native binary drift")
    out=e/name
    cmd=[sys.executable,str(Path(__file__).resolve()),"--exec",str(stage),str(out),str(exe)]
    env={"OPAL_PREFIX":str(rt),"OMPI_MCA_btl":"self,vader",
         "OMPI_MCA_btl_vader_single_copy_mechanism":"none","ARCANA_G46_MATRIX":"1"}
    result=run(out,cfg,cmd,env)
    if result["exit_code"] or result["remaining"]:
        raise ValueError("Native ASPECT execution failed")
if __name__=="__main__":
    if sys.argv[1]=="--exec":
        import os
        stage,out,exe=map(Path,sys.argv[2:])
        for file in stage.iterdir():
            shutil.copyfile(file,out/file.name)
        os.chdir(out)
        rt=exe.parents[1]
        loader=os.environ.copy()
        loader["LD_LIBRARY_PATH"]=str(rt/"lib")
        loader["OMPI_MCA_mca_base_component_path"]=str((Path(__file__).resolve().parents[3]/
            "ARCANA_ASPECT_TOOLS/udocker-state/containers/arcana-aspect-v310/ROOT/usr/lib/x86_64-linux-gnu/openmpi/lib/openmpi3"))
        mpi=rt/"bin/orterun"
        os.execve(mpi,[str(mpi),"-np","1","--bind-to","none",str(exe),"input.prm"],loader)
    else:
        main(Path(sys.argv[1]).resolve(),*sys.argv[2:4],int(sys.argv[4]) if len(sys.argv)>4 else 0)
