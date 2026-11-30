"""Derive a single R16 exact-coarse configuration from the R15 vector adapter."""
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r15"))
from vector_gamg import build,replace


def prepare(source,out,controls,modes):
    build(source,out/"solver.cc")
    text=controls.read_text()
    text=replace(text,"  ck(PCSetType(diagonal, PCJACOBI));",
        "  ck(PCSetType(diagonal, PCCHOLESKY));\n  ck(PCFactorSetMatSolverType(diagonal, MATSOLVERMUMPS));")
    text=replace(text,"  archive_matrix(coarseA", "  ck(MatSetOption(coarseA, MAT_SPD, PETSC_TRUE));\n  archive_matrix(coarseA")
    (out/"bounded_chebyshev.hh").write_text(text)
    text=replace(modes.read_text(),'  std::ifstream in("/tmp/modes.txt");',
        '  auto *path=std::getenv("ARCANA_PRIVATE_MODE_FILE");\n  if (!path) throw std::runtime_error("missing private mode argument");\n  std::ifstream in(path);')
    (out/"vector_gamg.hh").write_text(text)


if __name__=="__main__":
    prepare(*(Path(v) for v in sys.argv[1:]))
