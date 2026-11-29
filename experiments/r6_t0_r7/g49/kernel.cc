// Independent native Q2/Q1 cubed-sphere action on a serial topology fixture.
#include <deal.II/base/mpi.h>
#include <deal.II/base/quadrature_lib.h>
#include <deal.II/base/tensor.h>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>

using Vec = dealii::Tensor<1,3>;
using Mat = dealii::Tensor<2,3>;
using Row = std::vector<std::pair<unsigned,double>>;
using Field = std::vector<double>;

static Vec axis(unsigned i)
{
  Vec a;
  a[i]=1.;
  return a;
}
static Vec cross(const Vec &a,const Vec &b)
{
  return dealii::cross_product_3d(a,b);
}
struct Cell
{
  unsigned patch;
  std::array<double,3> lo,hi;
  std::array<Row,27> u;
  std::array<Row,8> p;
  std::array<std::array<Row,4>,2> l;
};
struct Mapping
{
  Vec x, radial, du, dv;
  Mat jac;
};
static Mapping geometry(const Cell &c,const Vec &z)
{
  const unsigned i=c.patch/2;
  const Vec n=(c.patch%2?-1.:1.)*axis(i);
  const Vec a=axis((i+1)%3), b=cross(n,a);
  const double xi=c.lo[0]+(c.hi[0]-c.lo[0])*z[0];
  const double eta=c.lo[1]+(c.hi[1]-c.lo[1])*z[1];
  const double r=1.+c.lo[2]+(c.hi[2]-c.lo[2])*z[2];
  const double d=std::sqrt(1.+xi*xi+eta*eta);
  const Vec e=(n+xi*a+eta*b)/d;
  Mapping result;
  result.x=r*e;
  result.radial=e;
  result.du=(r*(c.hi[0]-c.lo[0])/d)*(a-e*xi/d);
  result.dv=(r*(c.hi[1]-c.lo[1])/d)*(b-e*eta/d);
  for(unsigned j=0;j<3;++j)
  {
    result.jac[j][0]=result.du[j];
    result.jac[j][1]=result.dv[j];
    result.jac[j][2]=e[j]*(c.hi[2]-c.lo[2]);
  }
  return result;
}
struct Basis
{
  std::array<double,27> u;
  std::array<Vec,27> du;
  std::array<double,8> p;
};
static Basis basis(const Vec &z,const Mat &inverse)
{
  double l[3][3], dx[3][3];
  for(unsigned a=0;a<3;++a)
  {
    const double t=z[a], s=2*t-1;
    l[a][0]=s*(t-1); l[a][1]=4*t*(1-t); l[a][2]=s*t;
    dx[a][0]=4*t-3; dx[a][1]=4-8*t; dx[a][2]=4*t-1;
  }
  Basis values;
  for(unsigned j=0;j<27;++j)
  {
    const unsigned i=j/9,k=j/3%3,h=j%3;
    values.u[j]=l[0][i]*l[1][k]*l[2][h];
    Vec derivative;
    derivative[0]=dx[0][i]*l[1][k]*l[2][h];
    derivative[1]=l[0][i]*dx[1][k]*l[2][h];
    derivative[2]=l[0][i]*l[1][k]*dx[2][h];
    values.du[j]=dealii::transpose(inverse)*derivative;
  }
  for(unsigned j=0;j<8;++j)
  {
    double p=1.;
    for(unsigned a=0;a<3;++a)
      p*=((j>>(2-a))&1)?z[a]:1-z[a];
    values.p[j]=p;
  }
  return values;
}
static double gather(const Row &row,const Field &x,unsigned stride=1,unsigned component=0)
{
  double v=0.;
  for(const auto &entry:row)
    v+=entry.second*x.at(stride*entry.first+component);
  return v;
}
static void scatter(const Row &row,Field &x,double v,unsigned stride=1,unsigned component=0)
{
  for(const auto &entry:row)
    x.at(stride*entry.first+component)+=entry.second*v;
}
static void read_row(std::istream &in,Row &row)
{
  unsigned n;
  if(!(in>>n) || n==0 || n>64)
    throw std::runtime_error("constraint size");
  double sum=0.;
  row.resize(n);
  for(auto &entry:row)
  {
    if(!(in>>entry.first>>entry.second))
      throw std::runtime_error("constraint payload");
    sum+=entry.second;
  }
  if(std::abs(sum-1.)>1e-10)
    throw std::runtime_error("constraint partition of unity");
}
struct Layout
{
  unsigned nv,np,nl;
  unsigned gauge() const { return nv+np+nl; }
};
struct Diagnostics
{
  explicit Diagnostics(unsigned size):reaction(size) {}
  Vec force,moment;
  Field reaction;
  double work=0., dg2=0., volume=0.;
  std::array<double,2> area{{0.,0.}};
};
static void assemble(const Cell &cell,const Layout &layout,const std::array<Field,3> &input,
                     std::array<Field,3> &y,Field &rhs,Diagnostics &diag)
{
  const unsigned nv=layout.nv,g=layout.gauge();
  const dealii::QGauss<3> volume(16);
  const dealii::QGauss<2> surface(16);
  std::array<std::array<Vec,27>,3> u;
  std::array<std::array<double,8>,3> p;
  for(unsigned v=0;v<3;++v)
  {
    for(unsigned j=0;j<27;++j)
      for(unsigned a=0;a<3;++a)
        u[v][j][a]=gather(cell.u[j],input[v],3,a);
    for(unsigned j=0;j<8;++j)
      p[v][j]=gather(cell.p[j],input[v]);
  }
  for(unsigned q=0;q<volume.size();++q)
  {
    Vec z;
    for(unsigned a=0;a<3;++a) z[a]=volume.point(q)[a];
    const Mapping m=geometry(cell,z);
    const double det=dealii::determinant(m.jac);
    if(det<=0.) throw std::runtime_error("negative cubed-sphere Jacobian");
    const double w=volume.weight(q)*det;
    diag.volume+=w;
    const Basis b=basis(z,dealii::invert(m.jac));
    const double r=m.x.norm(), pi=std::acos(-1.);
    const Vec f=(pi*pi*std::cos(pi*(r-1))+4*pi*std::sin(pi*(r-1))/r)*cross(axis(2),m.x)+axis(2)+.4*m.x;
    std::array<Vec,3> rot;
    for(unsigned a=0;a<3;++a)
    {
      rot[a]=cross(axis(a),m.x);
      rhs[nv-3+a]+=w*(rot[a]*f);
    }
    for(unsigned j=0;j<27;++j)
      for(unsigned a=0;a<3;++a)
        scatter(cell.u[j],rhs,w*b.u[j]*f[a],3,a);
    for(unsigned v=0;v<3;++v)
    {
      const auto &x=input[v];
      Vec U;
      Mat gradient;
      double P=0.;
      for(unsigned j=0;j<27;++j)
      {
        U+=b.u[j]*u[v][j];
        gradient+=dealii::outer_product(u[v][j],b.du[j]);
      }
      for(unsigned a=0;a<3;++a) U+=x[nv-3+a]*rot[a];
      for(unsigned j=0;j<8;++j) P+=b.p[j]*p[v][j];
      const double div=dealii::trace(gradient);
      const Mat sigma=gradient+dealii::transpose(gradient);
      Vec rotation_gauge;
      for(unsigned a=0;a<3;++a)
      {
        rotation_gauge+=x[g+a]*rot[a];
        y[v][g+a]+=w*(rot[a]*U);
      }
      y[v][g+3]+=w*P;
      for(unsigned a=0;a<3;++a) y[v][nv-3+a]+=w*(rot[a]*rotation_gauge);
      for(unsigned j=0;j<27;++j)
      {
        Vec residual=sigma*b.du[j]-P*b.du[j]+b.u[j]*rotation_gauge;
        for(unsigned a=0;a<3;++a) scatter(cell.u[j],y[v],w*residual[a],3,a);
      }
      for(unsigned j=0;j<8;++j) scatter(cell.p[j],y[v],w*b.p[j]*(-div+x[g+3]));
    }
  }
  for(unsigned side=0;side<2;++side)
  {
    if(cell.l[side][0].empty()) continue;
    std::array<double,4> dg{{0.,0.,0.,0.}};
    for(unsigned q=0;q<surface.size();++q)
    {
      Vec z;
      z[0]=surface.point(q)[0]; z[1]=surface.point(q)[1]; z[2]=side;
      const Mapping m=geometry(cell,z);
      const Basis b=basis(z,dealii::invert(m.jac));
      const double w=surface.weight(q)*cross(m.du,m.dv).norm();
      const Vec n=(side?1.:-1.)*m.radial;
      diag.area[side]+=w;
      for(unsigned v=0;v<3;++v)
      {
        Vec U;
        double L=0.;
        for(unsigned j=0;j<27;++j) U+=b.u[j]*u[v][j];
        for(unsigned a=0;a<3;++a)
          U+=input[v][nv-3+a]*cross(axis(a),m.x);
        for(unsigned j=0;j<4;++j) L+=b.p[2*j+side]*gather(cell.l[side][j],input[v]);
        for(unsigned j=0;j<4;++j) scatter(cell.l[side][j],y[v],w*b.p[2*j+side]*(U*n));
        for(unsigned j=0;j<27;++j)
          for(unsigned a=0;a<3;++a)
            scatter(cell.u[j],y[v],w*L*b.u[j]*n[a],3,a);
        for(unsigned a=0;a<3;++a) y[v][nv-3+a]+=w*L*(cross(axis(a),m.x)*n);
        if(v==1)
        {
          const Vec traction=-L*n;
          diag.force+=w*traction;
          diag.moment+=w*cross(m.x,traction);
          for(unsigned j=0;j<4;++j) dg[j]+=w*b.p[2*j+side]*(U*n);
          for(unsigned j=0;j<27;++j)
            for(unsigned a=0;a<3;++a)
              scatter(cell.u[j],diag.reaction,w*b.u[j]*traction[a],3,a);
          for(unsigned a=0;a<3;++a)
            diag.reaction[nv-3+a]+=w*(cross(axis(a),m.x)*traction);
          Vec test;
          for(unsigned j=0;j<27;++j)
            for(unsigned a=0;a<3;++a)
              for(const auto &entry:cell.u[j])
                test[a]+=b.u[j]*entry.second*std::sin(3*entry.first+a+.234);
          for(unsigned a=0;a<3;++a) test+=std::sin(nv-3+a+.234)*cross(axis(a),m.x);
          diag.work+=w*(test*traction);
        }
      }
    }
    for(double v:dg) diag.dg2+=v*v;
  }
}
int main(int argc,char **argv)
{
  dealii::Utilities::MPI::MPI_InitFinalize mpi(argc,argv,1);
  if(dealii::Utilities::MPI::n_mpi_processes(MPI_COMM_WORLD)!=1 || argc!=3)
    throw std::runtime_error("rank-one kernel prerequisite");
  std::ifstream in(argv[1]);
  unsigned n;
  Layout layout;
  if(!(in>>n>>layout.nv>>layout.np>>layout.nl) || (n!=62 && n!=496))
    throw std::runtime_error("frozen topology size");
  const auto size=layout.gauge()+4;
  std::array<Field,3> x{{Field(size),Field(size),Field(size)}}, y{{Field(size),Field(size),Field(size)}};
  Diagnostics diag(size);
  Field rhs(size);
  for(unsigned j=0;j<size;++j)
  {
    x[0][j]=std::sin(j+.73);
    if(!(in>>x[1][j])) throw std::runtime_error("trial vector");
    x[2][j]=j<layout.gauge()?x[1][j]:0.;
  }
  for(unsigned k=0;k<n;++k)
  {
    Cell cell;
    if(!(in>>cell.patch) || cell.patch>5) throw std::runtime_error("patch");
    for(unsigned j=0;j<3;++j)
      if(!(in>>cell.lo[j]>>cell.hi[j])) throw std::runtime_error("bounds");
    for(auto &row:cell.u) read_row(in,row);
    for(auto &row:cell.p) read_row(in,row);
    for(unsigned s=0;s<2;++s)
      if((s?cell.hi[2]:cell.lo[2])==s)
        for(auto &row:cell.l[s]) read_row(in,row);
    assemble(cell,layout,x,y,rhs,diag);
  }
  std::ofstream out(argv[2]);
  out<<std::setprecision(17);
  for(unsigned j=0;j<size;++j) out<<y[0][j]<<' '<<rhs[j]<<' '<<y[1][j]<<' '<<y[2][j]<<'\n';
  if(!out) throw std::runtime_error("native output");
  const unsigned nv=layout.nv;
  Vec discrete_force,body,torque;
  double work=0., reaction2=0., velocity2=0.;
  for(unsigned j=0;j<nv;++j)
  {
    work+=std::sin(j+.234)*diag.reaction[j];
    reaction2+=diag.reaction[j]*diag.reaction[j];
    velocity2+=x[1][j]*x[1][j];
    if(j<nv-3)
    {
      discrete_force[j%3]+=diag.reaction[j];
      body[j%3]+=rhs[j];
    }
    else torque[j-(nv-3)]+=diag.reaction[j];
  }
  const double scale=std::max(1.,std::sqrt(reaction2)), pi=std::acos(-1.);
  std::ofstream audit(std::string(argv[2])+".audit");
  audit<<std::setprecision(17)
       <<(diag.force-discrete_force).norm()/scale<<' '
       <<(diag.moment-torque).norm()/scale<<' '
       <<std::abs(diag.work-work)/scale<<' '
       <<(diag.force+body).norm()/std::max(1.,diag.force.norm())<<' '
       <<std::sqrt(diag.dg2)/std::max(1.,std::sqrt(velocity2))<<' '
       <<std::abs(diag.volume/(28*pi/3)-1.)<<' '
       <<std::abs(diag.area[0]/(4*pi)-1.)<<' '
       <<std::abs(diag.area[1]/(16*pi)-1.)<<'\n';
  if(!audit) throw std::runtime_error("mechanics output");
}
