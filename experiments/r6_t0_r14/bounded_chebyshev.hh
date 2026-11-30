#include <limits>

static std::string hierarchy_prefix;

static void archive_matrix(Mat matrix, const std::string &label)
{
  if (hierarchy_prefix.empty()) return;
  PetscViewer viewer;
  ck(PetscViewerBinaryOpen(PETSC_COMM_WORLD, (hierarchy_prefix+label).c_str(), FILE_MODE_WRITE, &viewer));
  ck(MatView(matrix, viewer));
  ck(PetscViewerDestroy(&viewer));
}

static void bound_smoother(KSP smoother, PetscInt level, const char *direction)
{
  Mat A, P;
  ck(KSPGetOperators(smoother, &A, &P));
  if (A != P) throw std::runtime_error("different smoother operators");
  PetscBool symmetric;
  ck(MatIsSymmetric(A, 1e-13, &symmetric));
  if (!symmetric) throw std::runtime_error("nonsymmetric smoother matrix");
  PetscInt lo, hi;
  ck(MatGetOwnershipRange(A, &lo, &hi));
  double local = 0.;
  int valid = 1, all_valid = 0;
  for (PetscInt i = lo; i < hi; ++i)
  {
    PetscInt count;
    const PetscInt *columns;
    const PetscScalar *values;
    ck(MatGetRow(A, i, &count, &columns, &values));
    double diagonal = 0., upper = 0.;
    for (PetscInt j = 0; j < count; ++j)
    {
      upper = std::nextafter(upper + std::abs(values[j]), INFINITY);
      if (columns[j] == i) diagonal = values[j];
    }
    ck(MatRestoreRow(A, i, &count, &columns, &values));
    if (!(diagonal > 0.) || !std::isfinite(upper)) valid = 0;
    else local = std::max(local, std::nextafter(upper / diagonal, INFINITY));
  }
  double global;
  MPI_Allreduce(&local, &global, 1, MPI_DOUBLE, MPI_MAX, PETSC_COMM_WORLD);
  MPI_Allreduce(&valid, &all_valid, 1, MPI_INT, MPI_MIN, PETSC_COMM_WORLD);
  if (!all_valid || !(global >= 1.)) throw std::runtime_error("invalid diagonal or row sum");

  if (level > 0)
  {
    const double upper = 1.000001 * global, lower = 0.1 * upper;
    PC jacobi;
    ck(KSPSetType(smoother, KSPCHEBYSHEV));
    ck(KSPSetNormType(smoother, KSP_NORM_NONE));
    ck(KSPSetTolerances(smoother, PETSC_DEFAULT, PETSC_DEFAULT, PETSC_DEFAULT, 3));
    ck(KSPGetPC(smoother, &jacobi));
    ck(PCSetType(jacobi, PCJACOBI));
    ck(KSPChebyshevEstEigSet(smoother, 0., 0., 0., 0.));
    ck(KSPChebyshevSetEigenvalues(smoother, upper, lower));
    ck(PetscPrintf(PETSC_COMM_WORLD, "spectrum level %d %s row_bound %.17g lower %.17g upper %.17g\n",
                   int(level), direction, global, lower, upper));
  }
  else ck(PetscPrintf(PETSC_COMM_WORLD,"coarse spectrum row_bound %.17g\n",global));
}

static void qualify_hierarchy(PC pc, PetscInt levels)
{
  KSP coarse;
  ck(PCMGGetCoarseSolve(pc, &coarse));
  PC diagonal;
  ck(KSPGetPC(coarse, &diagonal));
  ck(KSPSetType(coarse, KSPPREONLY));
  ck(PCSetType(diagonal, PCJACOBI));
  bound_smoother(coarse, 0, "coarse");
  Mat coarseA;
  ck(KSPGetOperators(coarse, &coarseA, nullptr));
  archive_matrix(coarseA, ".A0");
  for (PetscInt level = 1; level < levels; ++level)
  {
    KSP down, up;
    ck(PCMGGetSmootherDown(pc, level, &down));
    ck(PCMGGetSmootherUp(pc, level, &up));
    Mat downA, upA;
    ck(KSPGetOperators(down, &downA, nullptr));
    ck(KSPSetOperators(up, downA, downA));
    ck(KSPGetOperators(up, &upA, nullptr));
    if (downA != upA) throw std::runtime_error("different smoother matrices");
    Mat interpolation, restriction;
    ck(PCMGGetInterpolation(pc, level, &interpolation));
    ck(PCMGGetRestriction(pc, level, &restriction));
    if (interpolation != restriction)
    {
      PetscBool transpose;
      ck(MatIsTranspose(interpolation, restriction, 1e-13, &transpose));
      if (!transpose) throw std::runtime_error("nonadjoint transfer");
    }
    archive_matrix(downA, ".A"+std::to_string(level));
    archive_matrix(interpolation, ".P"+std::to_string(level));
    bound_smoother(down, level, "down");
    bound_smoother(up, level, "up");
  }
}
