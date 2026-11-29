static PetscMatrix associated_pc(PetscMatrix A,KSP ksp,PC pc,const Layout &l,
                                 PetscInt first,PetscInt last,MPI_Comm comm)
{
  PetscMatrix P;
  ck(MatCreate(comm,&P));
  ck(MatSetSizes(P,last-first,last-first,l.gauge()+4,l.gauge()+4));
  ck(MatSetType(P,MATAIJ));
  PetscViewer viewer;
  ck(PetscViewerBinaryOpen(comm,"/mnt/block.petsc",FILE_MODE_READ,&viewer));
  ck(MatLoad(P,viewer));
  ck(PetscViewerDestroy(&viewer));
  ck(MatSetOption(P,MAT_SYMMETRIC,PETSC_TRUE));
  ck(MatSetOption(P,MAT_SPD,PETSC_TRUE));
  ck(KSPSetOperators(ksp,A,P));
  ck(KSPSetType(ksp,KSPMINRES));
  ck(KSPSetTolerances(ksp,1e-13,1e-14,PETSC_DEFAULT,1200));
  ck(PCSetType(pc,PCFIELDSPLIT));
  ck(PCFieldSplitSetType(pc,PC_COMPOSITE_ADDITIVE));
  std::vector<PetscInt> offsets{0};
#ifdef ARCANA_SEPARATE_COARSE
  offsets.push_back(l.nv-3);
#endif
  for(auto k:{l.nv,l.nv+l.np,l.gauge(),l.gauge()+4})
    offsets.push_back(k);
  for(unsigned k=0;k+1<offsets.size();++k)
  {
    std::vector<PetscInt> ids;
    for(auto j=std::max(first,offsets[k]);j<std::min(last,offsets[k+1]);++j) ids.push_back(j);
    IS block;
    ck(ISCreateGeneral(comm,ids.size(),ids.data(),PETSC_COPY_VALUES,&block));
    ck(PCFieldSplitSetIS(pc,std::to_string(k).c_str(),block));
    ck(ISDestroy(&block));
  }
  ck(PCSetUp(pc));
  KSP *children;
  PetscInt count;
  ck(PCFieldSplitGetSubKSP(pc,&count,&children));
  if(count!=offsets.size()-1) throw std::runtime_error("missing block");
  for(PetscInt j=0;j<count;++j)
  {
    PC inner;
    ck(KSPSetType(children[j],KSPPREONLY));ck(KSPGetPC(children[j],&inner));
    ck(PCSetType(inner,j==0?PCGAMG:PCJACOBI));
    if(j==0)
    {
      ck(KSPSetUp(children[j]));
      PetscInt levels;
      ck(PCMGGetLevels(inner,&levels));
      for(PetscInt level=1;level<levels;++level)
      {
        KSP smoother;
        PC jacobi;
        ck(PCMGGetSmoother(inner,level,&smoother));
        ck(KSPSetType(smoother,KSPCHEBYSHEV));
        ck(KSPSetTolerances(smoother,PETSC_DEFAULT,PETSC_DEFAULT,PETSC_DEFAULT,3));
        ck(KSPGetPC(smoother,&jacobi));ck(PCSetType(jacobi,PCJACOBI));
      }
    }
  }
  ck(PetscFree(children));
  return P;
}
