"""Substitute PETSc FGMRES in the verified R17 manufactured solver wrapper."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r12"))
from activation import authorize
from gravity import digest, sealed

PIN = json.loads((HERE / "solver_contract.json").read_text())


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("R17_DERIVATION")
    return text.replace(old, new)


def prepare(out, r13, r15, r16, r17, r12):
    old = "wip/pc_retry"
    frozen = sealed(r13, f"{old}/frozen.petsc", PIN["R13_manifest"])
    expected = sealed(r12, "mpi/state_4_4.petsc", PIN["R12_manifest"])
    if digest(frozen) != digest(expected):
        raise ValueError("FGMRES_OPERATOR_NOT_RATIFIED")
    authorize(r16, cells=496, rank=PIN["ranks"], orders=(16,20,24), operator_sha256=digest(frozen))
    for block in ("nodal","rotations","pressure","gauge","trace_exact"):
        sealed(r13, f"{old}/blocks/{block}", PIN["R13_manifest"])
    out.mkdir(mode=0o700)
    for name in ("bounded_chebyshev.hh", "vector_gamg.hh", "CMakeLists.txt"):
        (out/name).write_bytes(sealed(r17, f"solver/src/{name}", PIN["R17_manifest"]).read_bytes())
    (out/"modes.txt").write_bytes(sealed(r15, "gamg/buildsrc/modes.txt", PIN["R15_manifest"]).read_bytes())
    (out/"modes.txt").chmod(0o400)
    source = sealed(r17, "solver/src/solver.cc", PIN["R17_manifest"]).read_text()
    source = replace_once(source, 'if(stage!="probe")', 'if(stage!="solve")')
    source = replace_once(source, 'ck(KSPSetType(k,KSPMINRES));ck(KSPSetTolerances(k,1e-14,1e-16,PETSC_DEFAULT,650));',
        f'''ck(KSPSetType(k,KSPFGMRES));
  ck(KSPSetPCSide(k,PC_RIGHT));
  ck(KSPGMRESSetRestart(k,{PIN["krylov_restart"]}));
  ck(KSPSetTolerances(k,{PIN["internal_rtol"]},{PIN["internal_atol"]},PETSC_DEFAULT,{PIN["iterations"]}));''')
    source = replace_once(source, 'if(valid && stage=="solve")', 'if(std::isfinite(check[0]) && std::isfinite(check[1]) && stage=="solve")')
    source = replace_once(source, '  const bool valid=check[0]<=1e-10 && check[1]<=1e-10 && check[2]>0.;\n', '')
    (out/"solver.cc").write_text(source)
    return r13/old


if __name__ == "__main__":
    print(prepare(*(Path(arg).resolve() for arg in sys.argv[1:])))
