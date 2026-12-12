"""Private direct drhs readout and bounded land-only restart correction."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

from baseline import HERE,PARENT,R27,REPO,read,sha,write

sys.path.insert(0,str(HERE.parent/"r6_t0_r27"))
from exo_correction import R20,native,payload

LAND_BEFORE="""          if (dsnow(jhor) .le. 0.) then
             drhs(jhor) = 0.
             if (dwmax(jhor) > 0.) &
     &           drhs(jhor) = dwatc(jhor)/(drhsfull*dwmax(jhor))
          endif"""
LAND_AFTER=LAND_BEFORE.replace("if (dsnow(jhor) .le. 0.) then","if (dls(jhor) >= 0.5 .and. dsnow(jhor) .le. 0.) then")
SOURCE=R27/"work/exo_build/control"
TRACED=PARENT/"work/exo_build_recovered/traced"


def land_instrumented(text, corrected):
    body=LAND_AFTER if corrected else LAND_BEFORE
    begin=text.index("      subroutine landini")
    end=text.index("      end subroutine landini",begin)
    scope=text[begin:end]
    if scope.count(body)!=1 or scope.count("#if limitwater == 1")!=1:
        raise ValueError("Pinned restart loop is unbound")
    scope=scope.replace(body,"          call r29_wetness(jhor,0)\n"+body+"\n          call r29_wetness(jhor,1)")
    trace="""
      subroutine r29_wetness(j,phase)
      use landmod
      implicit none
      integer, intent(in) :: j,phase
      integer :: io
      if (nstep /= 23200 .and. nstep /= 0 .and. nstep /= 1) return
      open(newunit=io,file='r26_r29_wetness.bin',status='unknown',position='append', &
           access='stream',form='unformatted')
      write(io) nstep,j,phase,nrestart,naqua,drhs(j),dls(j),dsnow(j),dwatc(j),dwmax(j),drhsfull
      close(io)
      end subroutine r29_wetness
"""
    return text[:begin]+scope+text[end:]+trace


def build(case,kind):
    if kind=="corrected" and not read(case.parent/"exo_attribution.json")["confirmed"]:
        raise ValueError("No direct attribution admission")
    prior=r28_identity=read(PARENT/"work/exo_build_recovered/identity.json")
    r27=read(R27/"work/exo_build/build_identity.json")
    if subprocess.check_output(["gfortran","-dumpfullversion"],text=True).strip()!=r27["compiler"]:
        raise ValueError("Compiler identity drift")
    variants=("traced",) if kind=="attribution" else ("control","traced")
    identity={}
    for variant in variants:
        parent=SOURCE if variant=="control" else TRACED
        binary=r27["variants"]["control"]["binary_sha256"] if variant=="control" else prior["after"]
        if sha(parent/"plasim.x")!=binary or sha(parent/"glaciermod.f90")!=prior["physical_source_patch"]:
            raise ValueError("Baseline executable or R27 spm patch drift")
        if variant=="traced" and any(sha(parent/n)!=v["after_sha256"] for n,v in prior["observation_edits"].items()):
            raise ValueError("R28 observer drift")
        dst=case/variant
        shutil.copytree(parent,dst)
        land=dst/"landmod.f90"
        if sha(land)!=read(PARENT/"work/exo_attributed.json")["causal_attribution"]["source_anchor"]["landmod.f90"]["sha256"]:
            raise ValueError("R28 land source drift")
        source=land.read_text()
        if source.count(LAND_BEFORE)!=1:
            raise ValueError("Pinned land loop is unbound")
        if kind=="corrected":
            source=source.replace(LAND_BEFORE,LAND_AFTER)
        if variant=="traced":
            source=land_instrumented(source,kind=="corrected")
        land.write_text(source)
        subprocess.run(["make","-j1","OCEANCOUP=cpl_stub","plasim.x"],cwd=dst,check=True)
        identity[variant]={"parent_binary_sha256":binary,"binary_sha256":sha(dst/"plasim.x"),
                           "land_sha256":sha(land),"R27_glacier_sha256":sha(dst/"glaciermod.f90")}
    write(case/"identity.json",{"variants":identity,"kind":kind,
        "change":None if kind=="attribution" else {"before":LAND_BEFORE,"after":LAND_AFTER},
        "cold_start_scope":"Source-only: modified branch is guarded by native restart and limitwater.",
        "mixed_land_scope":"Land uses dls >= 0.5 consistent with sea coupling dls < 0.5; geographic qualification requires native mixed-mask support."})


def run(case,arm,variant):
    contract=read(HERE/"contract.json")
    if read(case.parent/"baseline.json")["contract_sha256"]!=sha(HERE/"contract.json"):
        raise ValueError("Stale authority")
    attribution=arm=="attribution"
    build_root=case.parent/("exo_build_attribution" if attribution else "exo_build_corrected")
    exe=build_root/variant/"plasim.x"
    if sha(exe)!=read(build_root/"identity.json")["variants"][variant]["binary_sha256"]:
        raise ValueError("Private executable drift")
    config=R20/"exo_native_NEW01/MOST_EXP_crashed"
    manifest=REPO.parent/"ARCANA_R6_T0_R20_DELIVERY_NEW01/extracted/R6_T0_P1R20_20261130_NEW01"
    parent_contract=read(HERE.parent/"r6_t0_r21/exo_contract.json")
    if sha(manifest/"MANIFEST.json")!=parent_contract["parent_manifest_sha256"]:
        raise ValueError("R20 parent drift")
    payload(config,manifest,exe)
    restart=config/"MOST_REST.00000"
    if sha(restart)!=parent_contract["parent_checkpoint_sha256"]:
        raise ValueError("R20 checkpoint drift")
    count={"continuous":161,"split":160,"resumed":1,"attribution":1}[arm]
    if attribution:
        restart=R27/"work/exo_split_control/model/plasim_status"
        assert sha(restart)==sha(PARENT/"work/exo_resumed/model/plasim_restart")
    elif arm=="resumed":
        predecessor=case.parent/f"exo_split_{variant}"
        if read(predecessor/"RUN_EXIT.json")["exit_code"]!=0:
            raise ValueError("Corrected split did not complete")
        restart=predecessor/"model/plasim_status"
    native(case/"model",config,restart,exe,count)


if __name__=="__main__":
    if sys.argv[1]=="build":
        build(Path.cwd(),sys.argv[2])
    else:
        run(Path.cwd(),*sys.argv[2:])
