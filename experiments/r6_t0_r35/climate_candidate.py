"""Inject an isolated manufactured two-owner surface post into the native lifecycle."""
from pathlib import Path
import shutil
import subprocess
import sys
import numpy as np
from initialize import CODE,REPO,read,sha,write

PARENT = REPO.parent/"ARCANA_R6_T0_R29_DELIVERY_NEW01/work/exo_build_corrected/control"
R20=REPO.parent/"ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1R20_20261130_NEW01"
CONFIG=R20/"exo_native_NEW01/MOST_EXP_crashed"


def build(root):
    root.mkdir()
    original=PARENT/"surfmod.f90"
    parent=read(REPO.parent/"ARCANA_R6_T0_R31_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R31_20261212_NEW01/climate.json")
    assert sha(original)==parent["native_reused_sources"]["surfmod.f90"]
    dst=root/"candidate"
    shutil.copytree(PARENT,dst)
    p=dst/"surfmod.f90"
    s=p.read_text()
    old="      if (n_sea_points > 0) call seastep\n"
    assert s.count(old)==1
    s=s.replace(old,old+"      call arcana_fractional_step\n")
    p.write_text(s+"\n"+(CODE/"fractional_hook.f90").read_text())
    # Existing dependent modules and link flags remain pinned. Recompile
    # only surfmod and relink the isolated provider.
    write(root/"contract.json",{"source_sha256":sha(original),"candidate_sha256":sha(p),
          "hook_sha256":sha(CODE/"fractional_hook.f90"),"restart_sha256":sha(CONFIG/"MOST_REST.00000"),
          "scope":"manufactured native tendency post, geographic importer unchanged",
          "max_steps":[1,2],"tolerance":1e-8})
    subprocess.run(["make","-j1","OCEANCOUP=cpl_stub","plasim.x"],cwd=dst,check=True)
    write(root/"runtime.json",{"binary_sha256":sha(dst/"plasim.x")})


def run(root,work,count):
    assert count in (1,2)
    assert sha(root/"candidate/plasim.x")==read(root/"runtime.json")["binary_sha256"]
    assert sha(CONFIG/"MOST_REST.00000")==read(root/"contract.json")["restart_sha256"]
    sys.path.insert(0,str(CODE.parent/"r6_t0_r21"))
    from exo_continue import native
    native(work,CONFIG,CONFIG/"MOST_REST.00000",root/"candidate/plasim.x",count)


def audit(work):
    a=np.loadtxt(work/"r35_fractional.txt",ndmin=2)
    assert a.shape[1]==17
    initial=a[:,3:7]
    final=a[:,7:11]
    posts=a[:,11:15]
    air=a[:,15:17]
    scale=np.maximum(abs(posts),1e-20)
    tile=float(np.max(abs(initial-final-posts)/np.maximum(abs(initial),1.)))
    assert np.all(final>=0)
    air_scale=np.maximum(np.abs(air),1e-20)
    error=float(np.max(abs(air-np.column_stack((posts[:,:2].sum(axis=1),posts[:,2:].sum(axis=1))))/air_scale))
    assert tile<=1e-12 and error<=1e-8
    return {"steps":len(a),"owner_residual_relative":tile,"native_tendency_residual_relative":error,
            "source":"actual dtdt/dqdt increment at native surfstep, manufactured independent two-tile stocks and prescribed exchange rates",
            "qualification":"PASS_MANUFACTURED_NATIVE_POST_ONLY","geographic":False,
            "trace_sha256":sha(work/"r35_fractional.txt"),"checkpoint_sha256":sha(work/"plasim_status")}


if __name__=="__main__":
    root=Path(sys.argv[2])
    if sys.argv[1]=="build":
        build(root)
    elif sys.argv[1]=="run":
        run(root,Path(sys.argv[3]),int(sys.argv[4]))
    else:
        write(Path(sys.argv[3]),audit(root))
