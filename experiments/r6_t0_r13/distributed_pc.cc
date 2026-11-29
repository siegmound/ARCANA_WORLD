#include <petscksp.h>
#include <algorithm>
#include <cmath>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <stdexcept>
#include <string>
#include <vector>
#include <array>

void ck(PetscErrorCode code)
{
  if(code) throw std::runtime_error("PETSc "+std::to_string(code));
}

Mat load(const std::string &path,PetscInt local=PETSC_DECIDE)
{
  Mat a; PetscViewer v;
  ck(MatCreate(PETSC_COMM_WORLD,&a));
  ck(MatSetSizes(a,local,local,PETSC_DECIDE,PETSC_DECIDE));
  ck(MatSetType(a,MATAIJ));
  ck(PetscViewerBinaryOpen(PETSC_COMM_WORLD,path.c_str(),FILE_MODE_READ,&v));
  ck(MatLoad(a,v));
  ck(PetscViewerDestroy(&v));
  return a;
}

struct Block
{
  IS ids=nullptr;
  Mat matrix=nullptr;
  KSP solver=nullptr;
};

Block make_block(PetscInt lo,PetscInt hi,PetscInt begin,PetscInt end,
                 const std::string &path,const std::string &mode)
{
  Block x;
  std::vector<PetscInt> ids;
  for(auto i=std::max(lo,begin);i<std::min(hi,end);++i) ids.push_back(i);
  ck(ISCreateGeneral(PETSC_COMM_WORLD,ids.size(),ids.data(),PETSC_COPY_VALUES,&x.ids));
  x.matrix=load(path,ids.size());
  ck(MatSetOption(x.matrix,MAT_SYMMETRIC,PETSC_TRUE));
  ck(KSPCreate(PETSC_COMM_WORLD,&x.solver));
  ck(KSPSetOperators(x.solver,x.matrix,x.matrix));
  ck(KSPSetType(x.solver,KSPPREONLY));
  PC pc;
  ck(KSPGetPC(x.solver,&pc));
  if(mode=="exact")
  {
    ck(PCSetType(pc,PCLU));
    ck(PCFactorSetMatSolverType(pc,MATSOLVERMUMPS));
  }
  else if(mode=="jacobi") ck(PCSetType(pc,PCJACOBI));
  else
  {
    ck(PCSetType(pc,PCGAMG));
    // Set a bounded graph before square-graph coarsening can fire.
    ck(PCGAMGSetSquareGraph(pc,0));
    ck(KSPSetUp(x.solver));
    PetscInt levels;
    ck(PCMGGetLevels(pc,&levels));
    for(PetscInt level=1;level<levels;++level)
    {
      KSP smoother; PC jacobi;
      ck(PCMGGetSmoother(pc,level,&smoother));
      ck(KSPSetType(smoother,KSPCHEBYSHEV));
      ck(KSPSetTolerances(smoother,PETSC_DEFAULT,PETSC_DEFAULT,PETSC_DEFAULT,3));
      ck(KSPGetPC(smoother,&jacobi));
      ck(PCSetType(jacobi,PCJACOBI));
    }
  }
  ck(KSPSetUp(x.solver));
  return x;
}

struct Action
{
  std::vector<Block> blocks;
  Block trace_mass;
  Mat trace_grad=nullptr;
  std::vector<Block> shifts;
  std::vector<double> weights;
  Vec t=nullptr,s=nullptr,v=nullptr;
};

#define TRY(expr) do { const auto status=(expr); if(status) return status; } while(false)
PetscErrorCode apply(PC pc, Vec x, Vec y)
{
  void *context=nullptr;
  TRY(PCShellGetContext(pc,&context));
  auto *a=static_cast<Action *>(context);
  TRY(VecSet(y,0.));
  for(auto &block:a->blocks)
  {
    Vec xx,yy;
    TRY(VecGetSubVector(x,block.ids,&xx));
    TRY(VecGetSubVector(y,block.ids,&yy));
    TRY(KSPSolve(block.solver,xx,yy));
    TRY(VecRestoreSubVector(y,block.ids,&yy));
    TRY(VecRestoreSubVector(x,block.ids,&xx));
  }
  if(!a->shifts.empty())
  {
    Vec xx,yy;
    const IS ids=a->trace_mass.ids;
    TRY(VecGetSubVector(x,ids,&xx));
    TRY(VecGetSubVector(y,ids,&yy));
    for(std::size_t k=0;k<a->weights.size();++k)
    {
      TRY(KSPSolve(a->shifts[k].solver,xx,a->t));
      TRY(MatMult(a->trace_grad,a->t,a->s));
      TRY(KSPSolve(a->trace_mass.solver,a->s,a->v));
      TRY(VecAXPY(yy,a->weights[k],a->v));
    }
    TRY(VecRestoreSubVector(y,ids,&yy));
    TRY(VecRestoreSubVector(x,ids,&xx));
  }
  return 0;
}

#undef TRY
std::array<double,3> probe(PC pc, Vec model)
{
  Vec x,y,u,v,s,t;
  ck(VecDuplicate(model,&x));ck(VecDuplicate(model,&y));ck(VecDuplicate(model,&u));
  ck(VecDuplicate(model,&v));ck(VecDuplicate(model,&s));ck(VecDuplicate(model,&t));
  PetscInt lo,hi;
  ck(VecGetOwnershipRange(x,&lo,&hi));
  double *xx,*yy;
  ck(VecGetArray(x,&xx));ck(VecGetArray(y,&yy));
  for(auto i=lo;i<hi;++i) { xx[i-lo]=std::sin(i+.42); yy[i-lo]=std::cos(1.21*i+.17); }
  ck(VecRestoreArray(x,&xx));ck(VecRestoreArray(y,&yy));
  ck(PCApply(pc,x,u));ck(PCApply(pc,y,v));
  ck(VecWAXPY(s,1.,x,y));ck(PCApply(pc,s,t));
  ck(VecAXPY(t,-1.,u));ck(VecAXPY(t,-1.,v));
  double a,b,p,q,f,g;
  ck(VecNorm(t,NORM_2,&a));ck(VecNorm(u,NORM_2,&b));ck(VecNorm(v,NORM_2,&g));
  const double lin=a/(b+g);
  ck(VecDot(x,v,&p));ck(VecDot(y,u,&q));ck(VecNorm(x,NORM_2,&f));
  const double sym=std::abs(p-q)/std::max(1.,f*g);
  ck(VecDot(x,u,&p));ck(VecDot(y,v,&q));
  for(auto z:{&x,&y,&u,&v,&s,&t}) ck(VecDestroy(z));
  return {lin,sym,std::min(p,q)};
}

void destroy(Block &b)
{
  if(b.solver) ck(KSPDestroy(&b.solver));
  if(b.matrix) ck(MatDestroy(&b.matrix));
  if(b.ids) ck(ISDestroy(&b.ids));
}

int main(int argc,char **argv)
{
  ck(PetscInitialize(&argc,&argv,nullptr,nullptr));
  if(argc!=3) throw std::runtime_error("case and output required");
  const std::string kind=argv[1], dest=argv[2];
  if(kind!="exact" && kind!="amg" && kind!="pressure" && kind!="rational")
    throw std::runtime_error("case scope");
  const double start=MPI_Wtime();
  ck(PetscLogDefaultBegin());
  int rank; MPI_Comm_rank(PETSC_COMM_WORLD,&rank);
  Mat A;
  PetscViewer bin;
  ck(MatCreate(PETSC_COMM_WORLD,&A));ck(MatSetType(A,MATAIJ));
  ck(PetscViewerBinaryOpen(PETSC_COMM_WORLD,"/mnt/frozen.petsc",FILE_MODE_READ,&bin));
  ck(MatLoad(A,bin));
  Vec x,b,r;
  ck(MatCreateVecs(A,&x,&b));ck(VecLoad(b,bin));ck(PetscViewerDestroy(&bin));
  ck(VecDuplicate(b,&r));
  PetscInt lo,hi,size;
  ck(VecGetOwnershipRange(b,&lo,&hi));ck(VecGetSize(b,&size));
  const PetscInt nv=12681,np=566,gauge=size-4;
  const std::string path="/mnt/blocks/";
  Action act;
  auto block=[&](PetscInt i,PetscInt j,const std::string &name,const std::string &method)
    {return make_block(lo,hi,i,j,path+name,method);};
  if(kind=="amg")
  {
    act.blocks.push_back(block(0,nv-3,"nodal","amg"));
    act.blocks.push_back(block(nv-3,nv,"rotations","exact"));
  }
  else act.blocks.push_back(block(0,nv,"velocity","exact"));
  act.blocks.push_back(block(nv,nv+np,"pressure",(kind=="pressure" || kind=="rational")?"jacobi":"exact"));
  act.blocks.push_back(block(gauge,size,"gauge","jacobi"));
  if(kind=="rational")
  {
    act.trace_mass=block(nv+np,gauge,"trace_mass","exact");
    PetscInt rows;
    ck(MatGetLocalSize(act.trace_mass.matrix,&rows,nullptr));
    act.trace_grad=load(path+"trace_grad",rows);
    ck(MatCreateVecs(act.trace_grad,&act.t,&act.s));ck(VecDuplicate(act.s,&act.v));
    std::ifstream weights(path+"rational_weights.txt");
    double value;
    while(weights>>value) act.weights.push_back(value);
    if(act.weights.size()!=24) throw std::runtime_error("rational poles");
    for(std::size_t i=0;i<act.weights.size();++i)
      act.shifts.push_back(block(nv+np,gauge,"shift_"+std::to_string(i),"exact"));
  }
  else act.blocks.push_back(block(nv+np,gauge,"trace_exact","exact"));
  KSP k; PC pc;
  ck(KSPCreate(PETSC_COMM_WORLD,&k));ck(KSPSetOperators(k,A,A));ck(KSPGetPC(k,&pc));
  ck(PCSetType(pc,PCSHELL));ck(PCShellSetContext(pc,&act));ck(PCShellSetApply(pc,apply));
  ck(KSPSetType(k,KSPMINRES));ck(KSPSetTolerances(k,1e-14,1e-16,PETSC_DEFAULT,650));
  ck(KSPSetUp(k));
  const double ready=MPI_Wtime();
  const auto check=probe(pc,b);
  const bool valid=check[0]<=1e-10 && check[1]<=1e-10 && check[2]>0.;
  int reason=0,iterations=0;
  double residual=-1.;
  if(valid)
  {
    ck(KSPSolve(k,b,x));
    KSPConvergedReason tag;
    ck(KSPGetConvergedReason(k,&tag));reason=tag;
    ck(KSPGetIterationNumber(k,&iterations));
    ck(MatMult(A,x,r));ck(VecAXPY(r,-1.,b));
    double n,q;
    ck(VecNorm(r,NORM_2,&n));ck(VecNorm(b,NORM_2,&q));
    residual=n/q;
    ck(PetscViewerBinaryOpen(PETSC_COMM_WORLD,(dest+".state").c_str(),FILE_MODE_WRITE,&bin));
    ck(VecView(x,bin));ck(PetscViewerDestroy(&bin));
  }
  const double ended=MPI_Wtime();
  std::ifstream info("/proc/self/smaps_rollup");
  std::string line; double pss=0.,aggregate=0.;
  while(std::getline(info,line)) if(line.rfind("Pss:",0)==0) pss=std::stod(line.substr(4));
  MPI_Reduce(&pss,&aggregate,1,MPI_DOUBLE,MPI_SUM,0,PETSC_COMM_WORLD);
  if(!rank)
  {
    std::ofstream o(dest+".json");o<<std::setprecision(17)
     <<"{\"linearity\":"<<check[0]<<",\"symmetry\":"<<check[1]<<",\"positivity_min_sample\":"<<check[2]
     <<",\"setup_s\":"<<ready-start<<",\"probe_and_solve_s\":"<<ended-ready<<",\"aggregate_PSS_KiB\":"<<aggregate
     <<",\"reason\":"<<reason<<",\"iterations\":"<<iterations<<",\"relative_original_residual\":"<<residual<<"}\n";
  }
  PetscViewer log;
  ck(PetscViewerASCIIOpen(PETSC_COMM_WORLD,(dest+".mpi").c_str(),&log));
  ck(PetscLogView(log));ck(PetscViewerDestroy(&log));
  ck(KSPDestroy(&k));
  for(auto &q:act.blocks) destroy(q);
  for(auto &q:act.shifts) destroy(q);
  destroy(act.trace_mass);
  if(act.trace_grad) { ck(VecDestroy(&act.t));ck(VecDestroy(&act.s));ck(VecDestroy(&act.v));ck(MatDestroy(&act.trace_grad)); }
  for(auto z:{&x,&b,&r}) ck(VecDestroy(z));
  ck(MatDestroy(&A));ck(PetscFinalize());
  return 0;
}
