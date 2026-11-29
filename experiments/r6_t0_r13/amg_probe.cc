// Exercise the frozen GAMG action and its components without running MINRES.
#define main saved_minres_main
#include "distributed_pc.cc"
#undef main

static std::array<double, 2> quadratic(Block &block, PetscInt offset)
{
  Vec x, y;
  ck(MatCreateVecs(block.matrix, &x, &y));
  PetscInt lo, hi;
  ck(VecGetOwnershipRange(x, &lo, &hi));
  std::array<double, 2> result{};
  for (unsigned sample = 0; sample < result.size(); ++sample)
  {
    double *a;
    ck(VecGetArray(x, &a));
    for (PetscInt i = lo; i < hi; ++i)
      a[i-lo] = sample ? std::cos(1.21*(i+offset)+.17) : std::sin(i+offset+.42);
    ck(VecRestoreArray(x, &a));
    ck(KSPSolve(block.solver, x, y));
    ck(VecDot(x, y, &result[sample]));
  }
  ck(VecDestroy(&x));
  ck(VecDestroy(&y));
  return result;
}

static void inspect(KSP ksp, Vec rhs, Vec &residual, PetscInt level, int rank)
{
  Mat a;
  ck(KSPGetOperators(ksp, &a, nullptr));
  Vec v, y, diagonal;
  ck(VecDuplicate(rhs, &v));
  ck(VecDuplicate(rhs, &y));
  ck(VecDuplicate(rhs, &diagonal));
  ck(MatGetDiagonal(a, diagonal));
  PetscReal dmin;
  ck(VecMin(diagonal, nullptr, &dmin));

  PetscBool original_guess;
  ck(KSPGetInitialGuessNonzero(ksp, &original_guess));
  ck(KSPSetInitialGuessNonzero(ksp, PETSC_FALSE));
  ck(VecSet(y, 0.));
  ck(KSPSolve(ksp, rhs, y));
  ck(KSPSetInitialGuessNonzero(ksp, original_guess));
  double action, action_energy;
  ck(VecDot(rhs, y, &action));
  ck(MatMult(a, y, v));
  ck(VecDot(y, v, &action_energy));
  ck(VecDuplicate(rhs, &residual));
  ck(VecWAXPY(residual, -1., v, rhs));

  // Rayleigh estimates from A v = lambda D v, independent of the KSP estimator.
  double estimate = 0.;
  if (dmin > 0)
  {
    ck(VecCopy(rhs, v));
    for (unsigned i = 0; i < 80; ++i)
    {
      ck(MatMult(a, v, y));
      double numerator, denominator;
      ck(VecDot(v, y, &numerator));
      ck(VecPointwiseMult(diagonal, diagonal, v));
      ck(VecDot(v, diagonal, &denominator));
      ck(MatGetDiagonal(a, diagonal));
      if (denominator == 0.) break;
      estimate = numerator / denominator;
      ck(VecPointwiseDivide(v, y, diagonal));
      ck(VecNormalize(v, nullptr));
    }
  }
  PetscInt n;
  ck(VecGetSize(rhs, &n));
  if (!rank)
    std::cout << "level " << level << " size " << n << " diagonal_min " << dmin
              << " action_quadratic " << action << " symmetric_smoothing_energy " << 2*action-action_energy
              << " scaled_top_Rayleigh " << estimate << '\n';
  ck(VecDestroy(&v));
  ck(VecDestroy(&y));
  ck(VecDestroy(&diagonal));
}

int main(int argc, char **argv)
{
  ck(PetscInitialize(&argc, &argv, nullptr, nullptr));
  int rank;
  MPI_Comm_rank(PETSC_COMM_WORLD, &rank);
  if (!rank) std::cout << std::setprecision(17);
  Mat a = load("/mnt/frozen.petsc");
  PetscInt lo, hi, n;
  ck(MatGetOwnershipRange(a, &lo, &hi));
  ck(MatGetSize(a, &n, nullptr));
  struct Spec { const char *name; PetscInt begin, end; const char *mode; };
  const Spec specs[] = {{"nodal", 0, 12678, "amg"}, {"rotations", 12678, 12681, "exact"},
                        {"pressure", 12681, 13247, "exact"}, {"trace_exact", 13247, n-4, "exact"},
                        {"gauge", n-4, n, "jacobi"}};
  std::array<double, 2> total{};
  for (const auto &s : specs)
  {
    auto block = make_block(lo, hi, s.begin, s.end, std::string("/mnt/blocks/")+s.name, s.mode);
    const auto q = quadratic(block, s.begin);
    for (unsigned i = 0; i < total.size(); ++i) total[i] += q[i];
    if (!rank) std::cout << "block " << s.name << " " << q[0] << " " << q[1] << '\n';
    if (s.begin == 0)
    {
      Vec rhs;
      ck(MatCreateVecs(block.matrix, &rhs, nullptr));
      PetscInt begin, end;
      ck(VecGetOwnershipRange(rhs, &begin, &end));
      double *data;
      ck(VecGetArray(rhs, &data));
      for (PetscInt i = begin; i < end; ++i)
        data[i-begin] = q[0] < q[1] ? std::sin(i+.42) : std::cos(1.21*i+.17);
      ck(VecRestoreArray(rhs, &data));
      PC pc;
      PetscInt levels;
      ck(KSPGetPC(block.solver, &pc));
      ck(PCMGGetLevels(pc, &levels));
      for (PetscInt level = levels-1; level > 0; --level)
      {
        KSP smoother, lower;
        ck(PCMGGetSmoother(pc, level, &smoother));
        Vec residual;
        inspect(smoother, rhs, residual, level, rank);
        if (level == 1) ck(PCMGGetCoarseSolve(pc, &lower));
        else ck(PCMGGetSmoother(pc, level-1, &lower));
        Mat transfer, lowerA;
        ck(PCMGGetRestriction(pc, level, &transfer));
        ck(KSPGetOperators(lower, &lowerA, nullptr));
        Vec next;
        ck(MatCreateVecs(lowerA, &next, nullptr));
        ck(MatRestrict(transfer, residual, next));
        ck(VecDestroy(&residual));
        ck(VecDestroy(&rhs));
        rhs = next;
      }
      KSP coarse;
      ck(PCMGGetCoarseSolve(pc, &coarse));
      Vec residual;
      inspect(coarse, rhs, residual, 0, rank);
      ck(VecDestroy(&residual));
      ck(KSPView(block.solver, PETSC_VIEWER_STDOUT_WORLD));
      ck(VecDestroy(&rhs));
    }
    destroy(block);
  }
  if (!rank) std::cout << "total " << total[0] << " " << total[1] << '\n';
  ck(MatDestroy(&a));
  ck(PetscFinalize());
  return 0;
}
