#include <deal.II/base/geometry_info.h>
#include <deal.II/base/mpi.h>
#include <deal.II/base/quadrature_lib.h>
#include <deal.II/distributed/tria.h>
#include <deal.II/dofs/dof_handler.h>
#include <deal.II/fe/fe_q.h>
#include <deal.II/fe/fe_values.h>
#include <deal.II/fe/mapping_q.h>
#include <deal.II/fe/mapping_q_cache.h>
#include <deal.II/grid/grid_generator.h>
#include <deal.II/grid/manifold_lib.h>

#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <vector>

using namespace dealii;
constexpr unsigned dim=3;
using Tria=parallel::distributed::Triangulation<dim>;
using Cell=Triangulation<dim>::cell_iterator;

int main(int argc,char **argv)
{
  Utilities::MPI::MPI_InitFinalize init(argc,argv,1);
  AssertThrow(Utilities::MPI::n_mpi_processes(MPI_COMM_WORLD)==1,ExcInternalError());
  using Mesh=Triangulation<dim>;
  const auto smooth=static_cast<Mesh::MeshSmoothing>(
      Mesh::limit_level_difference_at_vertices|Mesh::smoothing_on_refinement|Mesh::smoothing_on_coarsening);
  Tria mesh(MPI_COMM_WORLD,smooth,Tria::mesh_reconstruction_after_repartitioning);
  GridGenerator::hyper_shell(mesh,Point<dim>(),0.5,1.0,12,true);
  SphericalManifold<dim> sphere;
  mesh.set_manifold(99,sphere);
  for (const auto &cell : mesh.active_cell_iterators())
    cell->set_all_manifold_ids(99);
  mesh.refine_global(1);
  AssertThrow(mesh.n_global_active_cells()==96,ExcInternalError());

  std::ifstream plan("parents.txt");
  AssertThrow(plan.good(),ExcInternalError());
  std::set<std::string> marks;
  for (std::string id; plan>>id;)
    AssertThrow(marks.insert(id).second,ExcInternalError());
  AssertThrow(marks.size()==13,ExcInternalError());

  const MappingQGeneric<dim> original(4);
  const FE_Q<dim> fe(4);
  const auto &nodes=fe.get_unit_support_points();
  std::map<std::string,std::vector<Point<dim>>> before;
  for (const auto &cell : mesh.active_cell_iterators())
    {
      const auto key=cell->id().to_string();
      if (marks.count(key))
        {
          cell->set_refine_flag();
          auto &p=before[key];
          for (const auto &x:nodes)
            p.push_back(original.transform_unit_to_real_cell(cell,x));
        }
    }
  AssertThrow(before.size()==marks.size(),ExcInternalError());
  mesh.execute_coarsening_and_refinement();
  AssertThrow(mesh.n_global_active_cells()==187,ExcInternalError());

  double inactive_parent_error=0;
  MappingQCache<dim> restricted(4);
  restricted.initialize(mesh,[&](const Cell &cell){
      std::vector<Point<dim>> mapped;
      if (cell->level()==2)
        {
          const auto parent=cell->parent();
          const auto &saved=before.at(parent->id().to_string());
          unsigned child=0;
          while (child<parent->n_children() && parent->child(child)->id()!=cell->id())
            ++child;
          AssertThrow(child<parent->n_children(),ExcInternalError());
          for (unsigned i=0;i<nodes.size();++i)
            {
              inactive_parent_error=std::max(inactive_parent_error,
                  saved[i].distance(original.transform_unit_to_real_cell(parent,nodes[i])));
              mapped.push_back(original.transform_unit_to_real_cell(parent,
                  GeometryInfo<dim>::child_to_cell_coordinates(nodes[i],child)));
            }
        }
      else
        for (const auto &x:nodes)
          mapped.push_back(original.transform_unit_to_real_cell(cell,x));
      return mapped;
  });

  DoFHandler<dim> dofs(mesh);
  dofs.distribute_dofs(fe);
  std::ofstream cells("cells.txt"), boundary("boundary.txt"), interfaces("interfaces.txt");
  for (auto *s:{&cells,&boundary,&interfaces})
    *s << std::setprecision(17);
  std::cout << std::setprecision(17) << inactive_parent_error << '\n';
  const QGauss<dim> volume_rule(7);
  const QGauss<dim-1> face_rule(7);
  const auto flags=update_quadrature_points|update_normal_vectors|update_JxW_values;

  for (unsigned variant=0;variant<2;++variant)
    {
      const Mapping<dim> &map=(variant==0?static_cast<const Mapping<dim>&>(original):restricted);
      FEValues<dim> vol(map,fe,volume_rule,update_jacobians|update_JxW_values);
      FEFaceValues<dim> face(map,fe,face_rule,flags);
      FESubfaceValues<dim> subface(map,fe,face_rule,flags);
      auto emit=[&](std::ostream &out,const auto &values){
          for (const auto q:values.quadrature_point_indices())
            {
              const auto p=values.quadrature_point(q);
              const auto n=values.normal_vector(q);
              out << ' ' << p[0] << ' ' << p[1] << ' ' << p[2]
                  << ' ' << n[0] << ' ' << n[1] << ' ' << n[2]
                  << ' ' << values.JxW(q);
            }
          out << '\n';
      };

      for (const auto &cell : dofs.active_cell_iterators())
        {
          const auto id=cell->id().to_string();
          vol.reinit(cell);
          double det=std::numeric_limits<double>::infinity(),volume=0.;
          for (const auto q:vol.quadrature_point_indices())
            {
              const auto j=vol.jacobian(q);
              Tensor<2,dim> dx;
              for (unsigned i=0;i<dim;++i)
                for (unsigned k=0;k<dim;++k)
                  dx[i][k]=j[i][k];
              det=std::min(det,determinant(dx));
              volume+=vol.JxW(q);
            }
          cells << variant << ' ' << id << ' ' << volume << ' ' << det;
          for (const auto v:cell->vertex_indices())
            for (unsigned i=0;i<dim;++i)
              cells << ' ' << cell->vertex(v)[i];
          cells << '\n';

          for (const auto side:cell->face_indices())
            if (cell->at_boundary(side))
              {
                face.reinit(cell,side);
                boundary << variant << ' ' << id << ' ' << side << ' ' << cell->face(side)->boundary_id();
                emit(boundary,face);
              }
            else if (cell->face(side)->has_children())
              for (unsigned s=0;s<cell->face(side)->n_children();++s)
                {
                  const auto fine=cell->neighbor_child_on_subface(side,s);
                  const auto fine_face=cell->neighbor_of_neighbor(side);
                  subface.reinit(cell,side,s);
                  face.reinit(fine,fine_face);
                  const auto key=id+"/"+std::to_string(side)+"/"+std::to_string(s)+"/"+
                     fine->id().to_string()+"/"+std::to_string(fine_face);
                  interfaces << variant << ' ' << key << " 0";
                  emit(interfaces,subface);
                  interfaces << variant << ' ' << key << " 1";
                  emit(interfaces,face);
                }
        }
    }
}
