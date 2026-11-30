"""Bind the archived R16 action probe to PETSc's packaged BoomerAMG."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r12"))
from gravity import sealed

PIN = json.loads((HERE / "solver_contract.json").read_text())


def prepare(out, r13, r15, r16):
    out.mkdir(mode=0o700)
    source = sealed(r16, "backend/buildsrc/solver.cc", PIN["R16_manifest"]).read_text()
    prior = r13 / "wip/pc_retry"
    for name in ("frozen.petsc", "blocks/nodal", "blocks/rotations", "blocks/pressure", "blocks/gauge", "blocks/trace_exact"):
        sealed(r13, f"wip/pc_retry/{name}", PIN["R13_manifest"])
    for name in ("bounded_chebyshev.hh", "vector_gamg.hh", "CMakeLists.txt"):
        (out / name).write_bytes(sealed(r16, f"backend/buildsrc/{name}", PIN["R16_manifest"]).read_bytes())
    modes = sealed(r15, "gamg/buildsrc/modes.txt", PIN["R15_manifest"])
    (out / "modes.txt").write_bytes(modes.read_bytes())
    (out / "modes.txt").chmod(0o400)
    start = source.index("    ck(PCSetType(pc,PCGAMG));")
    end = source.index("    qualify_hierarchy(pc,levels);", start) + len("    qualify_hierarchy(pc,levels);")
    options = "\n".join(f'    ck(PetscOptionsSetValue(nullptr, "-pc_hypre_boomeramg_{k}", "{v}"));'
                        for k, v in PIN["options"].items())
    source = source[:start] + '''    ck(PCSetType(pc,PCHYPRE));
    ck(PCHYPRESetType(pc,"boomeramg"));
''' + options + '''
    ck(PCSetFromOptions(pc));
    ck(KSPSetUp(x.solver));
    ck(PCView(pc,PETSC_VIEWER_STDOUT_WORLD));
''' + source[end:]
    source = source.replace('if(stage!="probe" && stage!="solve")', 'if(stage!="probe")')
    anchor = "  ck(KSPView(k,PETSC_VIEWER_STDOUT_WORLD));"
    insert = '''  // Test the nodal inverse on each archived mode via the residual of B A v.
  Mat nodal = act.blocks.front().matrix;
  Vec mode, rhs, estimate;
  ck(MatCreateVecs(nodal,&mode,&rhs)); ck(VecDuplicate(mode,&estimate));
  PetscInt begin,end;
  ck(VecGetOwnershipRange(mode,&begin,&end));
  for(unsigned j=0;j<6;++j)
  {
    std::ifstream input(std::getenv("ARCANA_PRIVATE_MODE_FILE"));
    double *owned;
    ck(VecGetArray(mode,&owned));
    for(PetscInt i=0;i<12678;++i)
      for(unsigned column=0;column<6;++column)
      {
        double value;
        if(!(input>>value)) throw std::runtime_error("mode evidence");
        if(column==j && i>=begin && i<end) owned[i-begin]=value;
      }
    ck(VecRestoreArray(mode,&owned));
    ck(MatMult(nodal,mode,rhs));
    ck(KSPSolve(act.blocks.front().solver,rhs,estimate));
    double norm, energy;
    ck(VecAXPY(estimate,-1.,mode));
    ck(VecNorm(estimate,NORM_2,&norm));
    ck(MatMult(nodal,estimate,rhs));
    ck(VecDot(estimate,rhs,&energy));
    ck(PetscPrintf(PETSC_COMM_WORLD,"mode %u L2 %.17g energy_squared %.17g\\n",j,norm,energy));
  }
  for(auto item:{&mode,&rhs,&estimate}) ck(VecDestroy(item));
'''
    if source.count(anchor) != 1:
        raise ValueError("ARCHIVED_PROBE_SHAPE")
    (out / "solver.cc").write_text(source.replace(anchor, insert + anchor))
    return prior


if __name__ == "__main__":
    print(prepare(*(Path(x).resolve() for x in sys.argv[1:])))
