// SPDX-License-Identifier: GPL-2.0-or-later
// Native geometry audit; no changes to solution, forcing, mapping or boundary law.
#include <aspect/postprocess/interface.h>
#include <aspect/simulator_access.h>
#include <deal.II/fe/fe_values.h>
#include <deal.II/fe/fe_q.h>
#include <deal.II/fe/mapping_q1.h>
#include <deal.II/base/quadrature_lib.h>
#include <fstream>
#include <iomanip>
#include <array>
namespace aspect {namespace Postprocess {
template<int dim>class G47Geometry:public Interface<dim>,public SimulatorAccess<dim>{
 public:std::pair<std::string,std::string> execute(TableHandler&)override{
  if constexpr(dim!=3){AssertThrow(false,ExcMessage("G47 3D"));return {};}
  else{
   AssertThrow(Utilities::MPI::n_mpi_processes(this->get_mpi_communicator())==1,ExcMessage("G47 initial geometry oracle1rank"));
   const auto &dh=this->get_dof_handler();const auto &fe=this->get_fe();const auto &vel=this->introspection().extractors.velocities;const auto &map=this->get_mapping();
   auto stream=[&](std::string n){std::ofstream f(this->get_output_directory()+n);AssertThrow(f.good(),ExcMessage("G47 output"));f<<std::scientific<<std::setprecision(17);return f;};
   auto controls=stream("G47_MAP_CONTROLS.dat");FE_Q<dim> q4(4);const auto unit=q4.get_unit_support_points();
   for(const auto &cell:dh.active_cell_iterators())if(cell->is_locally_owned())for(unsigned j=0;j<unit.size();++j){auto x=map.transform_unit_to_real_cell(cell,unit[j]);controls<<cell->id().to_string()<<' '<<cell->level()<<' '<<j;for(unsigned k=0;k<dim;++k)controls<<' '<<unit[j][k];for(unsigned k=0;k<dim;++k)controls<<' '<<x[k];controls<<'\n';}
   for(unsigned order:{3u,5u,7u}){
    QGauss<dim-1> q(order);auto out=stream("G47_PAIRED_FACES_Q"+std::to_string(order)+".dat");auto ids=stream("G47_PAIR_TOPOLOGY_Q"+std::to_string(order)+".dat");
    auto flags=update_values|update_quadrature_points|update_normal_vectors|update_JxW_values;
    FEFaceValues<dim> a(map,fe,q,flags);FESubfaceValues<dim> sub(map,fe,q,flags);
    for(const auto &cell:dh.active_cell_iterators())if(cell->is_locally_owned())for(auto face:cell->face_indices())if(!cell->at_boundary(face)&&!cell->neighbor_is_coarser(face)){
     bool adaptive=cell->face(face)->has_children();unsigned count=adaptive?cell->face(face)->n_children():1;
     for(unsigned s=0;s<count;++s){auto nb=adaptive?cell->neighbor_child_on_subface(face,s):cell->neighbor(face);if(!adaptive&&!(cell->id()<nb->id()))continue;
      unsigned nf=numbers::invalid_unsigned_int;for(auto f:nb->face_indices())if(!nb->at_boundary(f)&&nb->neighbor(f)==cell){nf=f;break;}AssertThrow(nf!=numbers::invalid_unsigned_int,ExcMessage("G47 neighbor face"));
      std::array<unsigned,4> cverts,fverts,perm;unsigned child=numbers::invalid_unsigned_int;
      if(adaptive){for(unsigned k=0;k<cell->face(face)->n_children();++k)if(cell->face(face)->child(k)->index()==nb->face(nf)->index())child=k;AssertThrow(child!=numbers::invalid_unsigned_int,ExcMessage("G47 subface identity"));}
      for(unsigned k=0;k<4;++k){unsigned v=GeometryInfo<dim>::standard_to_real_face_vertex(k,cell->face_orientation(face),cell->face_flip(face),cell->face_rotation(face));cverts[k]=adaptive?cell->face(face)->child(child)->vertex_index(v):cell->face(face)->vertex_index(v);fverts[k]=nb->vertex_index(GeometryInfo<dim>::face_to_cell_vertices(nf,k));}
      for(unsigned k=0;k<4;++k){perm[k]=numbers::invalid_unsigned_int;for(unsigned j=0;j<4;++j)if(cverts[k]==fverts[j])perm[k]=j;AssertThrow(perm[k]!=numbers::invalid_unsigned_int,ExcMessage("G47 topological permutation"));}
      std::vector<Point<dim-1>> fq;for(unsigned k=0;k<q.size();++k){double u=q.point(k)[0],v=q.point(k)[1];Point<dim-1> z;double w[4]={(1-u)*(1-v),u*(1-v),(1-u)*v,u*v};for(unsigned j=0;j<4;++j)z+=w[j]*GeometryInfo<dim-1>::unit_cell_vertex(perm[j]);fq.push_back(z);}
      FEFaceValues<dim> b(map,fe,Quadrature<dim-1>(fq,q.get_weights()),flags);b.reinit(nb,nf);if(adaptive)sub.reinit(cell,face,s);else a.reinit(cell,face);
      const FEFaceValuesBase<dim> &av=adaptive?static_cast<const FEFaceValuesBase<dim>&>(sub):static_cast<const FEFaceValuesBase<dim>&>(a);
      std::vector<Tensor<1,dim>> ua(q.size()),ub(q.size());av[vel].get_function_values(this->get_solution(),ua);b[vel].get_function_values(this->get_solution(),ub);
      std::string key=cell->id().to_string()+"/"+std::to_string(face)+"/"+(adaptive?std::to_string(s):"-")+"/"+nb->id().to_string();
      ids<<key<<' '<<adaptive<<' '<<cell->level()<<' '<<nb->level()<<' '<<face<<' '<<nf<<' '<<child;for(auto z:cverts)ids<<' '<<z;for(auto z:fverts)ids<<' '<<z;for(auto z:perm)ids<<' '<<z;ids<<'\n';
      for(unsigned k=0;k<q.size();++k){out<<key<<' '<<k<<' '<<adaptive<<' '<<av.JxW(k)<<' '<<b.JxW(k)<<' '<<q.point(k)[0]<<' '<<q.point(k)[1]<<' '<<fq[k][0]<<' '<<fq[k][1];for(const auto &x:{av.quadrature_point(k),b.quadrature_point(k)})for(unsigned j=0;j<dim;++j)out<<' '<<x[j];for(const auto &x:{av.normal_vector(k),b.normal_vector(k),ua[k],ub[k]})for(unsigned j=0;j<dim;++j)out<<' '<<x[j];out<<'\n';}
     }
    }
   }
   // Declared candidate: nested restrictions of the root Q1 map. No live map substitution.
   MappingQ1<dim> nested;FE_Q<dim> vfe(2);QGauss<dim-1> q(7);FEFaceValues<dim> boundary(nested,vfe,q,update_quadrature_points|update_normal_vectors|update_JxW_values);auto out=stream("G47_NESTED_ROOT_BOUNDARY.dat");
   for(auto cell=this->get_triangulation().begin(0);cell!=this->get_triangulation().end(0);++cell)for(auto face:cell->face_indices())if(cell->at_boundary(face)){boundary.reinit(cell,face);for(unsigned k=0;k<q.size();++k){out<<cell->id().to_string()<<' '<<face<<' '<<k<<' '<<cell->face(face)->boundary_id()<<' '<<boundary.JxW(k);for(unsigned j=0;j<dim;++j)out<<' '<<boundary.quadrature_point(k)[j];for(unsigned j=0;j<dim;++j)out<<' '<<boundary.normal_vector(k)[j];out<<'\n';}}
   return {"G47 geometry audit:","paired native Q4; nested root Q1 candidate diagnostic only"};
  }
 }
};
ASPECT_REGISTER_POSTPROCESSOR(G47Geometry,"arcana g47 geometry","Paired physical subface geometry, topology-selected permutations and nested-root boundary test; no state correction.")
}}
