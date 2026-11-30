#include <cstdlib>
static void vector_modes(Mat A)
{
  PetscInt lo, hi, n;
  ck(MatGetOwnershipRange(A,&lo,&hi));
  ck(MatGetSize(A,&n,nullptr));
  if (n!=12678 || lo%3 || hi%3) throw std::runtime_error("nodal block alignment");
  ck(MatSetBlockSize(A,3));
  std::ifstream in("/tmp/modes.txt");
  if (!in) throw std::runtime_error("mode input");
  auto *count=std::getenv("ARCANA_GAMG_MODES");
  if (!count) throw std::runtime_error("mode count");
  unsigned columns=std::stoul(count);
  if (columns!=3 && columns!=6) throw std::runtime_error("mode scope");
  std::vector<Vec> v(columns);
  std::vector<PetscScalar*> indices(columns);
  for (unsigned j=0;j<v.size();++j)
  {
    ck(MatCreateVecs(A,&v[j],nullptr));
    ck(VecGetArray(v[j],&indices[j]));
  }
  for (PetscInt i=0;i<n;++i)
    for (unsigned j=0;j<v.size();++j)
    {
      double mode;
      if (!(in>>mode)) throw std::runtime_error("mode coefficients");
      if (lo<=i && i<hi) indices[j][i-lo]=mode;
    }
  for (unsigned j=0;j<v.size();++j) ck(VecRestoreArray(v[j],&indices[j]));
  MatNullSpace space;
  ck(MatNullSpaceCreate(PETSC_COMM_WORLD,PETSC_FALSE,v.size(),v.data(),&space));
  ck(MatSetNearNullSpace(A,space));
  ck(MatNullSpaceDestroy(&space));
  for (auto &item:v) ck(VecDestroy(&item));
}
