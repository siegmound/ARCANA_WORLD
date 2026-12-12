#include <deal.II/base/function.h>
#include <deal.II/base/mpi.h>
#include <deal.II/base/quadrature_lib.h>
#include <deal.II/distributed/solution_transfer.h>
#include <deal.II/distributed/tria.h>
#include <deal.II/dofs/dof_handler.h>
#include <deal.II/fe/fe_q.h>
#include <deal.II/fe/fe_values.h>
#include <deal.II/grid/grid_generator.h>
#include <deal.II/lac/la_parallel_vector.h>
#include <deal.II/numerics/vector_tools.h>
#include <algorithm>
#include <array>
#include <iomanip>
#include <iostream>

using namespace dealii;
constexpr int dim=3;
using Vec=LinearAlgebra::distributed::Vector<double>;

class Polynomial : public Function<dim>
{
public:
  const unsigned int degree;
  const double shift;
  Polynomial(unsigned int d,double c) : degree(d),shift(c) {}
  double value(const Point<dim> &x,unsigned int=0) const override
  {
    return shift+x[0]+x[1]*x[2]+(degree==2 ? x[0]*x[0] : 0.);
  }
};

int main(int argc,char **argv)
{
  Utilities::MPI::MPI_InitFinalize mpi(argc,argv,1);
  parallel::distributed::Triangulation<dim> tria(MPI_COMM_WORLD);
  GridGenerator::hyper_cube(tria);
  tria.refine_global(1);
  const FE_Q<dim> q2(2), q1(1);
  DoFHandler<dim> vel(tria), p(tria);
  vel.distribute_dofs(q2);
  p.distribute_dofs(q1);
  Vec u(vel.locally_owned_dofs(),MPI_COMM_WORLD), a(p.locally_owned_dofs(),MPI_COMM_WORLD),
      b(p.locally_owned_dofs(),MPI_COMM_WORLD);
  const Polynomial u_ref(2,0), a_ref(1,0), b_ref(1,7);
  VectorTools::interpolate(vel,u_ref,u);
  VectorTools::interpolate(p,a_ref,a);
  VectorTools::interpolate(p,b_ref,b);
  parallel::distributed::SolutionTransfer<dim,Vec> uv(vel);
  parallel::distributed::SolutionTransfer<dim,Vec> pv(p);
  for (const auto &cell : tria.active_cell_iterators())
    if (cell->is_locally_owned() && cell->center()[0]<0.5)
      cell->set_refine_flag();
  tria.prepare_coarsening_and_refinement();
  uv.prepare_for_coarsening_and_refinement(u);
  pv.prepare_for_coarsening_and_refinement(std::vector<const Vec *>{&a,&b});
  tria.execute_coarsening_and_refinement();
  vel.distribute_dofs(q2);
  p.distribute_dofs(q1);
  Vec uu(vel.locally_owned_dofs(),MPI_COMM_WORLD), aa(p.locally_owned_dofs(),MPI_COMM_WORLD),
      bb(p.locally_owned_dofs(),MPI_COMM_WORLD);
  uv.interpolate(uu);
  std::vector<Vec *> pressure_output{&aa,&bb};
  pv.interpolate(pressure_output);
  Vec ue(vel.locally_owned_dofs(),MPI_COMM_WORLD), ae(p.locally_owned_dofs(),MPI_COMM_WORLD);
  VectorTools::interpolate(vel,u_ref,ue);
  VectorTools::interpolate(p,a_ref,ae);
  double du=0,da=0,dg=0;
  for (const auto i : vel.locally_owned_dofs()) du=std::max(du,std::abs(uu[i]-ue[i]));
  for (const auto i : p.locally_owned_dofs())
    {
      da=std::max(da,std::abs(aa[i]-ae[i]));
      dg=std::max(dg,std::abs(bb[i]-aa[i]-7.));
    }
  const QGauss<dim> rule(5);
  FEValues<dim> qu(q2,rule,update_values|update_JxW_values);
  FEValues<dim> qp(q1,rule,update_values|update_JxW_values);
  std::vector<double> vals(rule.size());
  double integral_u=0,integral_p=0;
  for (const auto &cell : vel.active_cell_iterators())
    if (cell->is_locally_owned())
      {
        qu.reinit(cell);
        qu.get_function_values(uu,vals);
        for (unsigned int q=0;q<rule.size();++q) integral_u+=vals[q]*qu.JxW(q);
      }
  for (const auto &cell : p.active_cell_iterators())
    if (cell->is_locally_owned())
      {
        qp.reinit(cell);
        qp.get_function_values(aa,vals);
        for (unsigned int q=0;q<rule.size();++q) integral_p+=vals[q]*qp.JxW(q);
      }
  std::cout << std::setprecision(17) << tria.n_global_active_cells() << ' ' << du << ' ' << da << ' '
            << dg << ' ' << integral_u << ' ' << integral_p << '\n';
}
