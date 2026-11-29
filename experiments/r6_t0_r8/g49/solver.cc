// Serial associated deal.II solver. Retained kernel supplies analytic geometry and quadrature.
#define main retained_kernel_main
#include "kernel_base.hh"
#undef main
#include <deal.II/dofs/dof_handler.h>
#include <deal.II/dofs/dof_tools.h>
#include <deal.II/fe/fe_q.h>
#include <deal.II/grid/grid_generator.h>
#include <deal.II/lac/affine_constraints.h>
#include <deal.II/lac/dynamic_sparsity_pattern.h>
#include <deal.II/lac/sparse_direct.h>
#include <algorithm>
#include <chrono>
#include <functional>
#include <map>
#include <numeric>
#include <sstream>
#define Vec PetscVector
#define Mat PetscMatrix
#include <petscksp.h>
#undef Vec
#undef Mat
#include <set>
#include <tuple>

using namespace dealii;

static std::array<Vec,3> chart(unsigned patch)
{
  const unsigned i=patch/2;
  const Vec n=(patch%2?-1.:1.)*axis(i), a=axis((i+1)%3);
  return {{a,cross(n,a),n}};
}
template<class Iterator>
static Cell logical_cell(const Iterator &cell)
{
  unsigned patch=0;
  auto c=cell->center();
  for(unsigned i=1;i<3;++i) if(std::abs(c[i])>std::abs(c[patch/2])) patch=2*i;
  patch+=c[patch/2]<0;
  const auto frame=chart(patch);
  Cell result;
  result.patch=patch;
  result.lo.fill(2);
  result.hi.fill(-2);
  for(unsigned j=0;j<8;++j)
  {
    Vec p;
    for(unsigned a=0;a<3;++a) p[a]=cell->vertex(j)[a];
    const double d=p*frame[2];
    std::array<double,3> x{{p*frame[0]/d,p*frame[1]/d,std::sqrt(3.)*d-1.}};
    for(unsigned a=0;a<3;++a)
    {
      const double v=std::round(x[a]*64.)/64.;
      if(std::abs(x[a]-v)>1e-10) throw std::runtime_error("carrier coordinate");
      result.lo[a]=std::min(result.lo[a],v);
      result.hi[a]=std::max(result.hi[a],v);
    }
  }
  return result;
}
static auto order(const Cell &c,unsigned n)
{
  std::array<int,3> base{{int(std::floor((c.lo[0]+1)*n/2)),
                         int(std::floor((c.lo[1]+1)*n/2)),
                         int(std::floor(c.lo[2]*n))}};
  return std::make_tuple(c.patch,base,c.lo);
}
static std::vector<Cell> topology(unsigned n,Triangulation<3> &mesh)
{
  // The six-cell flat carrier defines incidences only. All physical integration
  // uses geometry(), the qualified analytical cubed-sphere map.
  GridGenerator::hyper_shell(mesh,Point<3>(),1.,2.,6);
  mesh.set_all_manifold_ids(numbers::flat_manifold_id);
  mesh.refine_global(n==2?1:2);
  for(auto &c:mesh.active_cell_iterators())
  {
    const auto s=logical_cell(c);
    if(s.patch==0 && std::max(s.hi[0],s.hi[1])<=0.) c->set_refine_flag();
  }
  mesh.execute_coarsening_and_refinement();
  std::vector<Cell> cells;
  for(const auto &cell:mesh.active_cell_iterators()) cells.push_back(logical_cell(cell));
  std::sort(cells.begin(),cells.end(),[n](const Cell &a,const Cell &b){return order(a,n)<order(b,n);});
  if(cells.size()!=(n==2?62:496)) throw std::runtime_error("carrier topology size");
  return cells;
}
template<unsigned D>
static unsigned restrictions(std::vector<Cell> &cells,const DoFHandler<3> &handler)
{
  constexpr unsigned axis_n=D+1, count=axis_n*axis_n*axis_n;
  std::map<std::array<long long,3>,unsigned> lookup;
  std::vector<Vec> points;
  std::vector<std::array<unsigned,count>> ids(cells.size());
  for(unsigned k=0;k<cells.size();++k)
    for(unsigned i=0;i<count;++i)
    {
      Vec z;
      z[0]=double(i/(axis_n*axis_n))/D;
      z[1]=double(i/axis_n%axis_n)/D;
      z[2]=double(i%axis_n)/D;
      const Vec x=geometry(cells[k],z).x;
      std::array<long long,3> key{{llround(x[0]*1e12),llround(x[1]*1e12),llround(x[2]*1e12)}};
      const auto entry=lookup.emplace(key,points.size());
      if(entry.second) points.push_back(x);
      ids[k][i]=entry.first->second;
    }
  struct Parent { double volume=0.; unsigned cell=0; Vec z; };
  std::vector<Parent> parents(points.size());
  for(unsigned k=0;k<cells.size();++k)
  {
    const auto &c=cells[k];
    const auto frame=chart(c.patch);
    const double volume=(c.hi[0]-c.lo[0])*(c.hi[1]-c.lo[1])*(c.hi[2]-c.lo[2]);
    for(unsigned i=0;i<points.size();++i)
    {
      const auto &x=points[i];
      const double d=x*frame[2];
      if(d<=0 || parents[i].volume>=volume) continue;
      Vec z;
      const std::array<double,3> v{{x*frame[0]/d,x*frame[1]/d,x.norm()-1}};
      bool inside=true, boundary=false, nodal=true;
      for(unsigned a=0;a<3;++a)
      {
        z[a]=(v[a]-c.lo[a])/(c.hi[a]-c.lo[a]);
        inside&=z[a]>=-5e-11 && z[a]<=1.+5e-11;
        boundary|=std::min(std::abs(z[a]),std::abs(z[a]-1))<=5e-10;
        nodal&=std::abs(z[a]*D-std::round(z[a]*D))<=5e-10*D;
        // Dyadic grid from nested atlas.
        z[a]=std::round(z[a]*64.)/64.;
      }
      if(inside && boundary && !nodal) parents[i]={volume,k,z};
    }
  }
  unsigned free=0;
  std::vector<Row> lift(points.size());
  std::vector<bool> active(points.size(),false);
  for(unsigned i=0;i<points.size();++i) if(parents[i].volume==0.) lift[i]={{free++,1.}};
  AffineConstraints<double> carrier;
  DoFTools::make_hanging_node_constraints(handler,carrier);
  carrier.close();
  std::cout<<"Q"<<D<<" atlas nodes "<<points.size()<<" carrier DoFs "<<handler.n_dofs()
           <<" masters "<<free<<" carrier constraints "<<carrier.n_constraints()<<std::endl;
  if(free!=handler.n_dofs()-carrier.n_constraints())
    throw std::runtime_error("carrier mismatch: points "+std::to_string(points.size())+
        " DoFs "+std::to_string(handler.n_dofs())+" masters "+std::to_string(free)+
        " constraints "+std::to_string(carrier.n_constraints()));
  std::function<const Row &(unsigned)> expand=[&](unsigned i)->const Row &
  {
    if(!lift[i].empty()) return lift[i];
    if(active[i]) throw std::runtime_error("constraint cycle");
    active[i]=true;
    const auto &p=parents[i];
    const auto b=basis(p.z,Mat());
    std::map<unsigned,double> entries;
    for(unsigned j=0;j<count;++j)
    {
      const double w=D==2?b.u[j]:b.p[j];
      if(w!=0.) for(const auto &v:expand(ids[p.cell][j])) entries[v.first]+=w*v.second;
    }
    for(const auto &v:entries) if(v.second!=0.) lift[i].push_back(v);
    if(std::abs(std::accumulate(lift[i].begin(),lift[i].end(),0.,
                     [](double s,const auto &v){return s+v.second;})-1.)>1e-12)
      throw std::runtime_error("constraint partition");
    active[i]=false;
    return lift[i];
  };
  for(unsigned k=0;k<cells.size();++k)
    for(unsigned j=0;j<count;++j)
    {
      if constexpr(D==2) cells[k].u[j]=expand(ids[k][j]);
      else cells[k].p[j]=expand(ids[k][j]);
    }
  return free;
}

static std::vector<Row> cell_rows(const Cell &c,const Layout &layout)
{
  std::vector<Row> rows(100);
  for(unsigned i=0;i<27;++i)
    for(unsigned a=0;a<3;++a)
      for(const auto &v:c.u[i]) rows[3*i+a].emplace_back(3*v.first+a,v.second);
  for(unsigned a=0;a<3;++a) rows[81+a]={{layout.nv-3+a,1.}};
  for(unsigned j=0;j<8;++j) rows[84+j]=c.p[j];
  for(unsigned j=0;j<8;++j) rows[92+j]=c.l[j/4][j%4];
  for(unsigned j=0;j<4;++j) rows.push_back({{layout.gauge()+j,1.}});
  return rows;
}
extern "C" void dsyrk_(const char *,const char *,const int *,const int *,const double *,
                       const double *,const int *,const double *,double *,const int *);
static FullMatrix<double> local_matrix(const Cell &c,Field *local_rhs=nullptr)
{
  FullMatrix<double> A(104,104);
  QGauss<3> vol(16);
  QGauss<2> surf(16);
  constexpr int N=81;
  const int Q=6*vol.size();
  std::vector<double> strain(Q*N);
  for(unsigned q=0;q<vol.size();++q)
  {
    Vec z;
    for(unsigned a=0;a<3;++a) z[a]=vol.point(q)[a];
    const auto m=geometry(c,z);
    const double w=vol.weight(q)*determinant(m.jac);
    if(!(w>0)) throw std::runtime_error("jacobian");
    const auto b=basis(z,invert(m.jac));
    if(local_rhs)
    {
      const double r=m.x.norm(),pi=std::acos(-1.);
      const Vec f=(pi*pi*std::cos(pi*(r-1))+4*pi*std::sin(pi*(r-1))/r)*cross(axis(2),m.x)+axis(2)+.4*m.x;
      for(unsigned i=0;i<27;++i)
        for(unsigned a=0;a<3;++a) (*local_rhs)[3*i+a]+=w*b.u[i]*f[a];
      for(unsigned a=0;a<3;++a) (*local_rhs)[81+a]+=w*(cross(axis(a),m.x)*f);
    }
    for(unsigned i=0;i<27;++i)
      for(unsigned a=0;a<3;++a)
      {
        auto *s=strain.data()+N*6*q+3*i+a;
        unsigned j=0;
        for(unsigned l=0;l<3;++l)
          for(unsigned k=l;k<3;++k)
          {
            const double v=(a==l?b.du[i][k]:0.)+(a==k?b.du[i][l]:0.);
            s[N*j++]=v*std::sqrt(w*(l==k?.5:1.));
          }
        for(unsigned j=0;j<8;++j) A(84+j,3*i+a)-=w*b.p[j]*b.du[i][a];
        for(unsigned j=0;j<3;++j) A(100+j,3*i+a)+=w*b.u[i]*cross(axis(j),m.x)[a];
      }
    for(unsigned i=0;i<8;++i) A(103,84+i)+=w*b.p[i];
    for(unsigned a=0;a<3;++a)
      for(unsigned j=0;j<3;++j) A(100+a,81+j)+=w*(cross(axis(a),m.x)*cross(axis(j),m.x));
  }
  std::array<double,N*N> K{};
  const double one=1.,zero=0.;
  dsyrk_("U","N",&N,&Q,&one,strain.data(),&N,&zero,K.data(),&N);
  for(unsigned i=0;i<N;++i) for(unsigned j=i;j<N;++j) A(j,i)=K[i+j*N];
  for(unsigned side=0;side<2;++side)
  {
    if(c.l[side][0].empty()) continue;
    for(unsigned q=0;q<surf.size();++q)
    {
      Vec z;
      z[0]=surf.point(q)[0];z[1]=surf.point(q)[1];z[2]=side;
      const auto m=geometry(c,z);
      const auto b=basis(z,invert(m.jac));
      const auto n=(side?1.:-1.)*m.radial;
      const double w=surf.weight(q)*cross(m.du,m.dv).norm();
      for(unsigned j=0;j<4;++j)
        for(unsigned i=0;i<27;++i)
          for(unsigned a=0;a<3;++a) A(92+4*side+j,3*i+a)+=w*b.p[2*j+side]*b.u[i]*n[a];
    }
  }
  for(unsigned i=0;i<104;++i) for(unsigned j=i+1;j<104;++j) A(i,j)=A(j,i);
  return A;
}
static void initial_topology(unsigned n,std::vector<Cell> &cells,Layout &l)
{
  Triangulation<3> mesh;
  cells=topology(n,mesh);
  DoFHandler<3> u(mesh), p(mesh);
  FE_Q<3> q2(2),q1(1);
  u.distribute_dofs(q2);
  p.distribute_dofs(q1);
  l=Layout{3*restrictions<2>(cells,u)+3,restrictions<1>(cells,p),0};
  std::set<unsigned> boundary;
  for(const auto &c:cells)
    for(unsigned side=0;side<2;++side)
      if((side?c.hi[2]:c.lo[2])==side)
        for(unsigned j=0;j<4;++j)
          for(auto v:c.p[2*j+side]) boundary.insert(v.first);
  l.nl=boundary.size();
  std::map<unsigned,unsigned> lift;
  unsigned id=l.nv+l.np;
  for(auto j:boundary) lift[j]=id++;
  for(auto &c:cells)
  {
    for(unsigned s=0;s<2;++s)
      if((s?c.hi[2]:c.lo[2])==s)
        for(unsigned j=0;j<4;++j)
          for(auto v:c.p[2*j+s]) c.l[s][j].emplace_back(lift.at(v.first),v.second);
    for(auto &row:c.p) for(auto &v:row) v.first+=l.nv;
  }
}
static void shard(MPI_Comm comm,std::vector<Cell> &cells,Layout &l)
{
  const int rank=Utilities::MPI::this_mpi_process(comm);
  const int ranks=Utilities::MPI::n_mpi_processes(comm);
  unsigned sizes[3];
  if(rank==0) { sizes[0]=l.nv; sizes[1]=l.np; sizes[2]=l.nl; }
  MPI_Bcast(sizes,3,MPI_UNSIGNED,0,comm);
  l=Layout{sizes[0],sizes[1],sizes[2]};
  if(rank==0)
  {
    const int total=cells.size();
    for(int r=1;r<ranks;++r)
    {
      const int lo=total*r/ranks,hi=total*(r+1)/ranks;
      std::ostringstream o;
      o<<std::setprecision(17)<<hi-lo<<" ";
      const auto emit=[&](const Row &row)
      {
        o<<row.size()<<" ";
        for(const auto &v:row) o<<v.first<<" "<<v.second<<" ";
      };
      for(int i=lo;i<hi;++i)
      {
        const auto &c=cells[i];
        o<<c.patch<<" ";
        for(unsigned a=0;a<3;++a) o<<c.lo[a]<<" "<<c.hi[a]<<" ";
        for(auto &row:c.u) emit(row);
        for(auto &row:c.p) emit(row);
        for(unsigned side=0;side<2;++side)
          if((side?c.hi[2]:c.lo[2])==side)
            for(auto &row:c.l[side]) emit(row);
      }
      const auto text=o.str();
      MPI_Send(text.data(),text.size(),MPI_CHAR,r,0,comm);
    }
    cells.resize(total/ranks);
    cells.shrink_to_fit();
  }
  else
  {
    MPI_Status status;
    MPI_Probe(0,0,comm,&status);
    int count;
    MPI_Get_count(&status,MPI_CHAR,&count);
    std::string text(count,' ');
    MPI_Recv(text.data(),count,MPI_CHAR,0,0,comm,MPI_STATUS_IGNORE);
    std::istringstream in(text);
    unsigned n;
    in>>n;
    cells.resize(n);
    for(auto &c:cells)
    {
      in>>c.patch;
      for(unsigned a=0;a<3;++a) in>>c.lo[a]>>c.hi[a];
      for(auto &row:c.u) read_row(in,row);
      for(auto &row:c.p) read_row(in,row);
      for(unsigned side=0;side<2;++side)
        if((side?c.hi[2]:c.lo[2])==side)
          for(auto &row:c.l[side]) read_row(in,row);
    }
    if(!in) throw std::runtime_error("shard");
  }
}
static void ck(PetscErrorCode status)
{
  if(status) throw std::runtime_error("PETSc failure "+std::to_string(status));
}
static PetscMatrix block_preconditioner(PetscMatrix A,KSP ksp,PC pc,Layout l,
                                         PetscInt first,PetscInt last,MPI_Comm comm)
{
  PetscMatrix P;
  ck(MatDuplicate(A,MAT_DO_NOT_COPY_VALUES,&P));
  ck(MatSetOption(P,MAT_NEW_NONZERO_ALLOCATION_ERR,PETSC_FALSE));
  const PetscInt nodal=l.nv-3;
  for(PetscInt i=first;i<last;++i)
  {
    PetscInt size;
    const PetscInt *cols;
    const PetscScalar *values;
    ck(MatGetRow(A,i,&size,&cols,&values));
    double norm2=0.;
    for(int j=0;j<size;++j)
    {
      norm2+=values[j]*values[j];
      if(i<nodal && cols[j]<nodal)
        ck(MatSetValue(P,i,cols[j],values[j],ADD_VALUES));
    }
    ck(MatRestoreRow(A,i,&size,&cols,&values));
    const double d=std::sqrt(norm2);
    ck(MatSetValue(P,i,i,i<nodal?std::max(d*1e-4,1e-8):std::max(d,1e-8),ADD_VALUES));
  }
  ck(MatAssemblyBegin(P,MAT_FINAL_ASSEMBLY));ck(MatAssemblyEnd(P,MAT_FINAL_ASSEMBLY));
  ck(KSPSetOperators(ksp,A,P));ck(KSPSetType(ksp,KSPMINRES));
  ck(KSPSetTolerances(ksp,1e-13,1e-14,PETSC_DEFAULT,1200));
  ck(PCSetType(pc,PCFIELDSPLIT));ck(PCFieldSplitSetType(pc,PC_COMPOSITE_ADDITIVE));
  const PetscInt nv=l.nv,np=l.np,g=l.gauge();
  const std::array<PetscInt,5> split{{0,nv,nv+np,g,g+4}};
  for(unsigned k=0;k<4;++k)
  {
    std::vector<PetscInt> owned;
    for(auto i=std::max(first,split[k]);i<std::min(last,split[k+1]);++i) owned.push_back(i);
    IS is;
    ck(ISCreateGeneral(comm,owned.size(),owned.data(),PETSC_COPY_VALUES,&is));
    ck(PCFieldSplitSetIS(pc,std::to_string(k).c_str(),is));ck(ISDestroy(&is));
  }
  ck(PCSetUp(pc));
  KSP *children;
  PetscInt count;
  ck(PCFieldSplitGetSubKSP(pc,&count,&children));
  if(count!=4) throw std::runtime_error("block preconditioner");
  for(PetscInt i=0;i<count;++i)
  {
    PC inner;
    ck(KSPSetType(children[i],KSPPREONLY));ck(KSPGetPC(children[i],&inner));
    ck(PCSetType(inner,i==0?PCGAMG:PCJACOBI));
  }
  ck(PetscFree(children));
  return P;
}
static int distributed(unsigned n,const char *output,MPI_Comm comm,bool blocks,bool refine)
{
  const auto start=std::chrono::steady_clock::now();
  const int rank=Utilities::MPI::this_mpi_process(comm);
  std::vector<Cell> cells;
  Layout l;
  if(rank==0) initial_topology(n,cells,l);
  shard(comm,cells,l);
  const PetscInt size=l.gauge()+4;
  PetscMatrix A;
  ck(MatCreateAIJ(comm,PETSC_DECIDE,PETSC_DECIDE,size,size,160,nullptr,120,nullptr,&A));
  ck(MatSetOption(A,MAT_NEW_NONZERO_ALLOCATION_ERR,PETSC_FALSE));
  PetscVector b,x,v,y,residual;
  ck(MatCreateVecs(A,&x,&b));
  ck(VecDuplicate(x,&v)); ck(VecDuplicate(x,&y)); ck(VecDuplicate(x,&residual));
  PetscInt first,last;
  ck(VecGetOwnershipRange(x,&first,&last));
  unsigned long long off=0;
  for(const auto &c:cells)
  {
    const auto rows=cell_rows(c,l);
    Field rhs(rows.size());
    const auto K=local_matrix(c,&rhs);
    std::map<unsigned,std::map<PetscInt,double>> entries;
    for(unsigned j=0;j<rows.size();++j)
      for(auto a:rows[j])
      {
        ck(VecSetValue(b,a.first,a.second*rhs[j],ADD_VALUES));
        for(unsigned k=0;k<rows.size();++k)
          if(K(j,k)!=0.)
            for(auto t:rows[k]) entries[a.first][t.first]+=a.second*t.second*K(j,k);
      }
    for(const auto &row:entries)
    {
      const PetscInt i=row.first;
      std::vector<PetscInt> columns;
      std::vector<double> values;
      for(const auto &entry:row.second)
      {
        columns.push_back(entry.first);
        values.push_back(entry.second);
      }
      const PetscInt width=columns.size();
      if(i<first || i>=last) off+=width;
      ck(MatSetValues(A,1,&i,width,columns.data(),values.data(),ADD_VALUES));
    }
  }
  unsigned long long total_off=0;
  MPI_Reduce(&off,&total_off,1,MPI_UNSIGNED_LONG_LONG,MPI_SUM,0,comm);
  ck(MatAssemblyBegin(A,MAT_FINAL_ASSEMBLY));ck(MatAssemblyEnd(A,MAT_FINAL_ASSEMBLY));
  ck(VecAssemblyBegin(b));ck(VecAssemblyEnd(b));
  for(auto j=first;j<last;++j) ck(VecSetValue(v,j,std::sin(j+.73),INSERT_VALUES));
  ck(VecAssemblyBegin(v));ck(VecAssemblyEnd(v));
  ck(MatMult(A,v,y));
  const auto assembled=std::chrono::steady_clock::now();
  KSP ksp;
  PC pc;
  ck(KSPCreate(comm,&ksp));ck(KSPGetPC(ksp,&pc));
  PetscMatrix P=nullptr;
  if(blocks) P=block_preconditioner(A,ksp,pc,l,first,last,comm);
  else
  {
    ck(KSPSetOperators(ksp,A,A));ck(KSPSetType(ksp,KSPPREONLY));
    ck(PCSetType(pc,PCLU));ck(PCFactorSetMatSolverType(pc,MATSOLVERMUMPS));
  }
  ck(KSPSolve(ksp,b,x));
  if(refine)
  {
    PetscVector correction;
    ck(VecDuplicate(x,&correction));
    for(unsigned iteration=0;iteration<2;++iteration)
    {
      ck(MatMult(A,x,residual));
      ck(VecAYPX(residual,-1.,b));
      ck(KSPSolve(ksp,residual,correction));
      ck(VecAXPY(x,1.,correction));
    }
    ck(VecDestroy(&correction));
  }
  KSPConvergedReason reason;
  ck(KSPGetConvergedReason(ksp,&reason));
  PetscInt iterations;
  ck(KSPGetIterationNumber(ksp,&iterations));
  if(reason<=0 && !blocks) throw std::runtime_error("MPI factorization");
  ck(MatMult(A,x,residual));ck(VecAXPY(residual,-1.,b));
  PetscReal r1,r2;
  ck(VecNorm(residual,NORM_2,&r1));ck(VecNorm(b,NORM_2,&r2));
  const auto solved=std::chrono::steady_clock::now();
  VecScatter scatter_op;
  PetscVector all;
  ck(VecScatterCreateToZero(x,&scatter_op,&all));
  std::array<Field,4> result;
  unsigned j=0;
  for(PetscVector a:{y,b,x,residual})
  {
    ck(VecScatterBegin(scatter_op,a,all,INSERT_VALUES,SCATTER_FORWARD));
    ck(VecScatterEnd(scatter_op,a,all,INSERT_VALUES,SCATTER_FORWARD));
    if(rank==0)
    {
      const PetscScalar *p;
      ck(VecGetArrayRead(all,&p)); result[j].assign(p,p+size); ck(VecRestoreArrayRead(all,&p));
    }
    ++j;
  }
  if(rank==0)
  {
    std::ofstream f(output);
    f<<std::setprecision(17);
    for(int i=0;i<size;++i) f<<result[0][i]<<" "<<result[1][i]<<" "<<result[2][i]<<" "<<result[3][i]<<"\n";
    if(!f) throw std::runtime_error("distributed output");
    std::cout<<"assembled "<<std::chrono::duration<double>(assembled-start).count()
             <<" solve "<<std::chrono::duration<double>(solved-assembled).count()
             <<" residual "<<r1/r2<<" off-rank-entry contributions "<<total_off
             <<" iterations "<<iterations<<" reason "<<reason<<std::endl;
  }
  ck(VecScatterDestroy(&scatter_op));ck(VecDestroy(&all));
  ck(KSPDestroy(&ksp));if(P) ck(MatDestroy(&P));ck(VecDestroy(&residual));ck(VecDestroy(&y));ck(VecDestroy(&v));
  ck(VecDestroy(&b));ck(VecDestroy(&x));ck(MatDestroy(&A));
  return 0;
}
static void mechanical_audit(const std::vector<Cell> &cells,Layout l,const Vector<double> &state,
                             const Vector<double> &b,const char *output)
{
  const auto size=l.gauge()+4;
  std::array<Field,3> vectors{{Field(size),Field(size),Field(size)}}, applied=vectors;
  Field rhs_check(size);
  for(unsigned j=0;j<size;++j)
  {
    vectors[1][j]=state[j];
    if(j<l.gauge()) vectors[2][j]=state[j];
  }
  Diagnostics audit(size);
  for(const auto &c:cells) assemble(c,l,vectors,applied,rhs_check,audit);
  Vec force,moment,body;
  double work=0., norm2=0., r2=0., u2=0.;
  for(unsigned j=0;j<l.gauge();++j) r2+=std::pow(applied[2][j]-b[j],2);
  for(unsigned j=0;j<l.nv;++j)
  {
    work+=std::sin(j+.234)*audit.reaction[j];
    norm2+=std::pow(audit.reaction[j],2);
    u2+=state[j]*state[j];
    if(j<l.nv-3)
    {
      force[j%3]+=audit.reaction[j];
      body[j%3]+=b[j];
    }
    else moment[j-(l.nv-3)]+=audit.reaction[j];
  }
  const double scale=std::max(1.,std::sqrt(norm2));
  std::ofstream record(std::string(output)+".audit");
  record<<std::setprecision(17)<<std::sqrt(r2)/b.l2_norm()<<' '
        <<(force-audit.force).norm()/scale<<' '<<(moment-audit.moment).norm()/scale<<' '
        <<std::abs(work-audit.work)/scale<<' '<<(body+audit.force).norm()/std::max(1.,audit.force.norm())<<' '
        <<std::sqrt(audit.dg2)/std::max(1.,std::sqrt(u2))<<' '<<audit.volume<<' '
        <<audit.area[0]<<' '<<audit.area[1]<<'\n';
  if(!record) throw std::runtime_error("audit output");
}
int main(int argc,char **argv)
{
  Utilities::MPI::MPI_InitFinalize init(argc,argv,1);
  if(argc!=3 && argc!=4) throw std::runtime_error("arguments");
  const unsigned n=std::stoul(argv[1]);
  if(n!=2 && n!=4) throw std::runtime_error("mesh scope");
  const auto ranks=Utilities::MPI::n_mpi_processes(MPI_COMM_WORLD);
  if(ranks!=1)
  {
    if(ranks!=2 && ranks!=4 && ranks!=8) throw std::runtime_error("rank scope");
    const bool blocks=argc==4 && std::string(argv[3])=="blocks";
    const bool refine=argc==4 && std::string(argv[3])=="refine";
    if(argc==4 && (ranks!=2 || (!(blocks&&n==2) && !(refine&&n==4))))
      throw std::runtime_error("variant scope");
    return distributed(n,argv[2],MPI_COMM_WORLD,blocks,refine);
  }
  std::vector<Cell> cells;
  Layout l;
  initial_topology(n,cells,l);
  const auto size=l.gauge()+4;
  if(argc==4)
  {
    if(std::string(argv[3])!="audit") throw std::runtime_error("serial mode");
    std::ifstream source(argv[2]);
    Vector<double> state(size),b(size);
    for(unsigned j=0;j<size;++j)
    {
      double action,residual;
      if(!(source>>action>>b[j]>>state[j]>>residual)) throw std::runtime_error("state data");
    }
    mechanical_audit(cells,l,state,b,argv[2]);
    return 0;
  }
  DynamicSparsityPattern dsp(size);
  for(const auto &c:cells)
  {
    const auto rows=cell_rows(c,l);
    std::set<unsigned> x;
    for(const auto &r:rows) for(const auto &v:r) x.insert(v.first);
    const std::vector<unsigned> columns(x.begin(),x.end());
    for(auto i:x) dsp.add_entries(i,columns.begin(),columns.end(),true);
  }
  SparsityPattern sparsity;
  sparsity.copy_from(dsp);
  SparseMatrix<double> A(sparsity);
  std::array<Field,3> empty{{Field(size),Field(size),Field(size)}}, discard=empty;
  Field rhs(size);
  Diagnostics no_diag(size);
  for(const auto &c:cells)
  {
    assemble(c,l,empty,discard,rhs,no_diag);
    const auto rows=cell_rows(c,l);
    const auto K=local_matrix(c);
    for(unsigned j=0;j<rows.size();++j)
      for(unsigned k=0;k<rows.size();++k)
        if(K(j,k)!=0.)
          for(auto a:rows[j]) for(auto b:rows[k]) A.add(a.first,b.first,a.second*b.second*K(j,k));
  }
  Vector<double> b(size),state(size),test(size),out(size);
  for(unsigned j=0;j<size;++j) { b[j]=rhs[j];test[j]=std::sin(j+.73); }
  A.vmult(out,test);
  SparseDirectUMFPACK lu;
  lu.initialize(A);
  lu.vmult(state,b);
  Vector<double> residual(size);
  A.vmult(residual,state);
  residual-=b;
  std::ofstream f(argv[2]);
  f<<std::setprecision(17);
  for(unsigned j=0;j<size;++j) f<<out[j]<<" "<<rhs[j]<<" "<<state[j]<<" "<<residual[j]<<"\n";
  if(!f) throw std::runtime_error("output");
  mechanical_audit(cells,l,state,b,argv[2]);
  std::cout<<"cells "<<cells.size()<<" dofs "<<size<<" velocity "<<l.nv
           <<" pressure "<<l.np<<" trace "<<l.nl<<" residual "<<residual.l2_norm()/b.l2_norm()<<std::endl;
}
