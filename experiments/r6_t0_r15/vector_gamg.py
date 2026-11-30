"""Bind the R14 qualified Chebyshev controls to an existing vector GAMG."""
from itertools import product
from pathlib import Path
import sys

import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/"r6_t0_r14")]
from build_g49 import generate,replace
from quadrature import amr
from g48_sparse import restrictions


def constrained_modes(path, count=6, *, base=4):
    cells=amr(base)
    C,maps,_=restrictions(cells,2)
    coordinates=np.empty((C.shape[0],3))
    ref=np.array(list(product((-1.,0.,1.),repeat=3)))
    for c,m in zip(cells,maps,strict=True):
        coordinates[m]=c.map(ref)[0]
    free=np.flatnonzero(np.diff(C.indptr)==1)
    free=free[C.data[C.indptr[free]]==1.]
    ordering=C.indices[C.indptr[free]]
    assert len(free)==C.shape[1] and len(np.unique(ordering))==len(free)
    points=coordinates[free[np.argsort(ordering)]]
    rigid=np.concatenate((np.broadcast_to(np.eye(3),(len(points),3,3)),
                          np.cross(np.eye(3)[None,:,:],points[:,None,:]).transpose((0,2,1))),axis=2)
    Q,R=np.linalg.qr(rigid.reshape(-1,6))
    assert Q.shape==(3*C.shape[1],6) and abs(np.diag(R)).min()>1.
    np.savetxt(path,Q[:,:count],fmt="%.17g")


def build(source,out):
    generate(source,out)
    s=out.read_text()
    s=replace(s,"struct Block", '#include "vector_gamg.hh"\n\nstruct Block')
    s=replace(s,"    ck(PCSetType(pc,PCGAMG));","    vector_modes(x.matrix);\n    ck(PCSetType(pc,PCGAMG));")
    s=replace(s,"  ck(MatCreate(PETSC_COMM_WORLD,&A));ck(MatSetType(A,MATAIJ));","""  ck(MatCreate(PETSC_COMM_WORLD,&A));
  constexpr PetscInt n=13463;
  int ranks;
  MPI_Comm_size(PETSC_COMM_WORLD,&ranks);
  if(ranks!=4) throw std::runtime_error("vector scope");
  const PetscInt common=(n/ranks/3)*3, local=rank==ranks-1?n-(ranks-1)*common:common;
  ck(MatSetSizes(A,local,local,n,n));
  ck(MatSetType(A,MATAIJ));""")
    out.write_text(s)


if __name__=="__main__":
    build(Path(sys.argv[1]),Path(sys.argv[2]))
    constrained_modes(Path(sys.argv[3]), int(sys.argv[4]))
