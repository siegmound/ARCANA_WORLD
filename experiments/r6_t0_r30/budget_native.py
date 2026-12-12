"""One bounded observation variant of the exact R29 temporal provider."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

from identity import CODE, read, require, sha, write
from temporal import SOURCE, run

PHASE_SITES=(
    ("      call fluxstep","      call r30_budget(0)\n      call fluxstep\n      call r30_budget(1)"),
    ("      call rainstep","      call rainstep\n      call r30_budget(2)"),
    ("      call surfstep","      call surfstep\n      call r30_budget(3)"),
)
OBSERVER="""
      subroutine r30_budget(phase)
      use pumamod
      use oceanmod, only: ysst,ymld,yheat,yfldo,yfsst2,yqhd,ydsst,ypme,yroff,dtmix,nocean,nlsg,nfluko
      use icemod, only: xicec,xiced,xsnow
      implicit none
      integer, intent(in) :: phase
      integer :: io
      if (nstep<23040 .or. nstep>23200 .or. (nstep==23200 .and. phase/=0)) return
      open(newunit=io,file='r30_budget.bin',status='unknown',position='append', &
        access='stream',form='unformatted')
      write(io) nstep,phase,NHOR,NLEV,size(ysst,2)
      select case(phase)
      case(0)
        write(io) deltsec,ga,acpd,akap,dtmix,nocean,nlsg,nfluko,dsigma,gwd
        write(io) dp,dq(:,:NLEV),dql(:,:NLEV),dt(:,:NLEV),du(:,:NLEV),dv(:,:NLEV), &
          dls,dwatc,dsnow,xicec,xiced,xsnow,ysst,ymld
      case(1)
        write(io) devap,dshfl,dlhfl
      case(2)
        write(io) dprl,dprc,dprs,dqdt(:,:NLEV)
      case(3)
        write(io) dswfl(:,1),dlwfl(:,1),dswfl(:,NLEP),dlwfl(:,NLEP), &
          drunoff,yheat,yfldo,yfsst2,yqhd,ydsst,ypme,yroff,denergy
      end select
      close(io)
      end subroutine r30_budget
"""


def build(case):
    plan=require(case.parent,"WP4")["temporal"]
    assert sha(SOURCE/"plasim.f90")==plan["model_main_sha256"]
    assert sha(SOURCE/"plasim.x")==plan["binary_sha256"]
    assert sha(SOURCE/"plasimmod.f90")=="41a67d61c21a91e6960f86a64069790bcca2940ffe0031bdba735b4cb1435451"
    compiler=subprocess.check_output(["gfortran","-dumpfullversion"],text=True).strip()
    assert compiler=="13.3.0"
    dst=case/"traced"
    shutil.copytree(SOURCE,dst)
    path=dst/"plasim.f90"
    src=path.read_text()
    start=src.index("      subroutine gridpointd\n")
    stop=src.index("      subroutine spectrald", start)
    body=src[start:stop]
    for anchor,replacement in PHASE_SITES:
        assert body.count(anchor)==1
        body=body.replace(anchor,replacement)
    path.write_text(src[:start]+body+src[stop:]+OBSERVER)
    subprocess.run(["make","-j1","OCEANCOUP=cpl_stub","plasim.x"],cwd=dst,check=True)
    write(case/"identity.json",{"parent_binary_sha256":plan["binary_sha256"],"binary_sha256":sha(dst/"plasim.x"),
          "observer_source_sha256":sha(path),"compiler":compiler,"trace_clocks":[23040,23200],
          "trace_role":"annual1 control equivalence, phases prior to flux through surface and native ocean fields",
          "snapshot_end":"Next pre-flux gridpoint diagnostic; exact prognostic parity uses full annual checkpoint.",
          "conservation_thresholds":{"numerical_relative":1e-10,"whole_system_physical_discrepancy":None},
          "authority":"WP4; whole-system numerical adjudication requires represented stores and complete applied terms."})


if __name__=="__main__":
    case=Path.cwd()
    if sys.argv[1]=="build":
        build(case)
    else:
        require(case.parent,"WP4")
        b=case.parent/"build_budget_trace_bound"
        exe=b/"traced/plasim.x"
        assert sha(exe)==read(b/"identity.json")["binary_sha256"]
        run(case,"annual1",exe)
