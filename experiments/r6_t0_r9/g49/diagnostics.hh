static double aggregate_pss(MPI_Comm comm)
{
  double local=0.,total=0.;
  std::ifstream in("/proc/self/smaps_rollup");
  std::string line;
  while(std::getline(in,line))
    if(line.rfind("Pss:",0)==0)
    {
      std::istringstream values(line.substr(4));
      values>>local;
      break;
    }
  if(!(local>0.)) throw std::runtime_error("PSS unavailable");
  MPI_Reduce(&local,&total,1,MPI_DOUBLE,MPI_SUM,0,comm);
  return total;
}
static void export_operator(PetscMatrix matrix,PetscVector rhs,const std::string &prefix,MPI_Comm comm)
{
  PetscViewer viewer;
  ck(PetscViewerBinaryOpen(comm,(prefix+".petsc").c_str(),FILE_MODE_WRITE,&viewer));
  ck(PetscViewerBinarySetSkipInfo(viewer,PETSC_TRUE));
  ck(MatView(matrix,viewer));
  ck(VecView(rhs,viewer));
  ck(PetscViewerDestroy(&viewer));
}
static void common_matrix(const SparseMatrix<double> &A,const Vector<double> &b,
                          const Vector<double> &u,const std::string &prefix)
{
  PetscMatrix shared;
  PetscVector rhs,x;
  PetscInt n=A.m();
  std::vector<PetscInt> widths(n,0);
  for(PetscInt i=0;i<n;++i)
    for(auto it=A.begin(i);it!=A.end(i);++it) if(it->value()!=0.) ++widths[i];
  ck(MatCreateSeqAIJ(PETSC_COMM_SELF,n,n,0,widths.data(),&shared));
  ck(MatCreateVecs(shared,&x,&rhs));
  for(PetscInt i=0;i<n;++i)
  {
    for(auto it=A.begin(i);it!=A.end(i);++it)
      if(it->value()!=0.) ck(MatSetValue(shared,i,it->column(),it->value(),INSERT_VALUES));
    ck(VecSetValue(rhs,i,b[i],INSERT_VALUES));
  }
  ck(MatAssemblyBegin(shared,MAT_FINAL_ASSEMBLY));ck(MatAssemblyEnd(shared,MAT_FINAL_ASSEMBLY));
  ck(VecAssemblyBegin(rhs));ck(VecAssemblyEnd(rhs));
  export_operator(shared,rhs,prefix,PETSC_COMM_SELF);
  KSP ksp;
  PC pc;
  ck(KSPCreate(PETSC_COMM_SELF,&ksp));ck(KSPSetOperators(ksp,shared,shared));
  ck(KSPSetType(ksp,KSPPREONLY));ck(KSPGetPC(ksp,&pc));ck(PCSetType(pc,PCLU));
  ck(PCFactorSetMatSolverType(pc,MATSOLVERMUMPS));
  ck(KSPSolve(ksp,rhs,x));
  KSPConvergedReason reason;
  ck(KSPGetConvergedReason(ksp,&reason));
  if(reason<=0) throw std::runtime_error("same-matrix MUMPS");
  const PetscScalar *m;
  ck(VecGetArrayRead(x,&m));
  std::ofstream out(prefix+".common");
  out<<std::setprecision(17);
  for(PetscInt i=0;i<n;++i) out<<u[i]<<' '<<m[i]<<'\n';
  ck(VecRestoreArrayRead(x,&m));
  ck(KSPDestroy(&ksp));ck(VecDestroy(&x));ck(VecDestroy(&rhs));ck(MatDestroy(&shared));
  if(!out) throw std::runtime_error("same-matrix output");
}
