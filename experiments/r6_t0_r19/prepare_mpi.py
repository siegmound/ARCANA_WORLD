"""Rebind the sealed R18 experiment to certified dimensions and MPI ranks."""
import json
from pathlib import Path
import shutil
import sys

import numpy as np
from scipy import sparse

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/x) for x in ("r6_t0_r18","r6_t0_r15","r6_t0_r13","r6_t0_r12")]
from activation import authorize
from build_pc import write
from gravity import digest,load,sealed
from prepare_fgmres import PIN as PARENT, replace_once
from trace_norm import make_trace
from vector_gamg import constrained_modes

PIN=load(HERE/"mpi_contract.json")
R11="58b3ad08d1e741b84fbfedd6943f4849862cc8d2d9fec064baf7509e784dcd82"


def small_blocks(out,r11):
    files=("layout.json","operator.npz","velocity_mass.npz","pressure_mass.npz","trace_lift.npz","trace_L2_mass.npz")
    paths={name:sealed(r11,"s5_62/"+name,R11) for name in files}
    out.mkdir()
    nv=load(paths["layout.json"])["nv"]
    A=sparse.load_npz(paths["operator.npz"])
    W=A[:nv,:nv]+sparse.load_npz(paths["velocity_mass.npz"])
    W=(W+W.T)*.5
    write(out/"nodal",W[:-3,:-3])
    write(out/"rotations",W[-3:,-3:])
    write(out/"pressure",sparse.load_npz(paths["pressure_mass.npz"]))
    write(out/"gauge",sparse.diags(np.asarray(A[-4:,:-4].power(2).sum(axis=1)).ravel()))
    _,_,_,report=make_trace(paths["layout.json"].parent,lambda _,__,H,*args:write(out/"trace_exact",H),base=2)
    (out/"norm.json").write_text(json.dumps(report,indent=2))


def prepare(out,r11,r12,r13,r15,r16,r18):
    out.mkdir()
    src=out/"src"
    src.mkdir()
    seal=PIN["R18_manifest"]
    for name in ("solver.cc","CMakeLists.txt","bounded_chebyshev.hh","vector_gamg.hh"):
        shutil.copyfile(sealed(r18,"solver/src/"+name,seal),src/name)
    source=(src/"solver.cc").read_text()
    for old,new in (
       ("constexpr PetscInt n=13463;",'const PetscInt n=std::stol(std::getenv("ARCANA_N"));'),
       ('if(ranks!=4)', 'if(ranks!=std::stol(std::getenv("ARCANA_RANKS")))'),
       ("const PetscInt nv=12681,np=566,gauge=size-4;",'const PetscInt nv=std::stol(std::getenv("ARCANA_NV")),np=std::stol(std::getenv("ARCANA_NP")),gauge=size-4;'),
       ("i<12678","i<nv-3")):
        source=replace_once(source, old,new)
    (src/"solver.cc").write_text(source)
    mode=(src/"vector_gamg.hh").read_text()
    (src/"vector_gamg.hh").write_text(replace_once(mode,"n!=12678",'n!=std::stol(std::getenv("ARCANA_NV"))-3'))
    for cells in (62,496):
        support=out/str(cells)
        support.mkdir()
        base=2 if cells==62 else 4
        layout=load(sealed(r11,f"s5_{cells}/layout.json",R11))
        for rank in PIN["scope"][str(cells)]:
            parent=sealed(r12,f"mpi/state_{base}_{rank}.petsc",PARENT["R12_manifest"])
            authorize(r16,cells=cells,rank=rank,orders=(16,20,24),operator_sha256=digest(parent))
        shutil.copyfile(parent,support/"frozen.petsc")
        if cells==62:
            small_blocks(support/"blocks",r11)
            constrained_modes(support/"modes.txt",base=2)
        else:
            blocks=support/"blocks"
            blocks.mkdir()
            for name in ("nodal","rotations","pressure","gauge","trace_exact"):
                shutil.copyfile(sealed(r13,"wip/pc_retry/blocks/"+name,PARENT["R13_manifest"]),blocks/name)
            shutil.copyfile(sealed(r15,"gamg/buildsrc/modes.txt",PARENT["R15_manifest"]),support/"modes.txt")
        (support/"modes.txt").chmod(0o400)
        nv,npres=layout["nv"],layout["npres"]
        (support/"layout.json").write_text(json.dumps(dict(n=nv+npres+layout["nl"]+4,nv=nv,np=npres)))
    print("CERTIFIED_INPUTS_READY")


if __name__=="__main__":
    prepare(*(Path(a).resolve() for a in sys.argv[1:]))
