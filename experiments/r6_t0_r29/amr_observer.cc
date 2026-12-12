#include <aspect/simulator_access.h>
#include <aspect/simulator_signals.h>
#include <aspect/postprocess/interface.h>
#include <deal.II/dofs/dof_tools.h>
#include <deal.II/fe/fe_values.h>
#include <deal.II/fe/fe_values_extractors.h>
#include <deal.II/base/quadrature_lib.h>
#include <fstream>
#include <iomanip>
#include <limits>

namespace aspect
{
  namespace Postprocess
  {
    template<int dim> class R29AMR : public Interface<dim>, public SimulatorAccess<dim>
    {
      using Index = types::global_dof_index;
      mutable unsigned int initialization = 0;

      std::ofstream stream(const std::string &name) const
      {
        const auto rank = Utilities::MPI::this_mpi_process(this->get_mpi_communicator());
        std::ofstream output(this->get_output_directory() + "R29_" + name + "_r" + std::to_string(rank) + ".dat");
        AssertThrow(output.good(), ExcMessage("R29 observation open"));
        output << std::scientific << std::setprecision(std::numeric_limits<double>::max_digits10);
        return output;
      }

      void state(const std::string &phase) const
      {
        auto output = stream(phase);
        auto integrals = stream(phase+"_moments");
        const auto &dh = this->get_dof_handler();
        const auto &fe = this->get_fe();
        const auto &owned = dh.locally_owned_dofs();
        std::vector<Index> ids(fe.dofs_per_cell);
        FEValues<dim> volume(this->get_mapping(),fe,QGauss<dim>(5),update_values|update_JxW_values);
        std::vector<Vector<double>> values(volume.n_quadrature_points, Vector<double>(fe.n_components()));
        for (const auto &cell : dh.active_cell_iterators())
          if (cell->is_locally_owned())
            {
              cell->get_dof_indices(ids);
              for (unsigned int i=0;i<ids.size();++i)
                output << cell->id().to_string() << ' ' << cell->refine_flag_set() << ' ' << i
                       << ' ' << ids[i] << ' ' << fe.system_to_component_index(i).first << ' '
                       << owned.is_element(ids[i]) << ' ' << this->get_solution()[ids[i]] << ' '
                       << this->get_old_solution()[ids[i]] << '\n';
              volume.reinit(cell);
              volume.get_function_values(this->get_solution(),values);
              std::vector<double> moment(fe.n_components()+1,0.);
              for (unsigned int q=0;q<volume.n_quadrature_points;++q)
                {
                  const double w=volume.JxW(q);
                  moment[0]+=w;
                  for (unsigned int k=0;k<fe.n_components();++k) moment[k+1]+=w*values[q][k];
                }
              integrals << cell->id().to_string();
              for (const auto value : moment) integrals << ' ' << value;
              integrals << '\n';
            }
      }

      void affine() const
      {
        auto constraints=stream("C");
        auto support=stream("C_support");
        const auto &dh=this->get_dof_handler();
        const auto &fe=this->get_fe();
        const auto &owned=dh.locally_owned_dofs();
        const auto &C=this->get_current_constraints();
        std::map<Index,unsigned int> component;
        std::vector<Index> ids(fe.dofs_per_cell);
        for (const auto &cell : dh.active_cell_iterators())
          if (!cell->is_artificial())
            {
              cell->get_dof_indices(ids);
              for (unsigned int i=0;i<ids.size();++i)
                {
                  const unsigned int c=fe.system_to_component_index(i).first;
                  component[ids[i]]=c;
                  if (cell->is_locally_owned() && C.is_constrained(ids[i]))
                    support << cell->id().to_string() << ' ' << i << ' ' << ids[i] << ' ' << c << ' '
                            << owned.is_element(ids[i]) << '\n';
                }
            }
        for (const auto &line : C.get_lines())
          if (owned.is_element(line.index))
            {
              constraints << line.index << " -1 " << line.inhomogeneity << ' ' << component.at(line.index) << '\n';
              for (const auto &entry : line.entries)
                constraints << line.index << ' ' << entry.first << ' ' << entry.second << ' '
                            << component.at(line.index) << '\n';
            }
      }

      void interfaces() const
      {
        auto output=stream("interfaces");
        const auto &dh=this->get_dof_handler();
        const auto &fe=this->get_fe();
        const auto &map=this->get_mapping();
        const auto flags=update_values|update_gradients|update_quadrature_points|update_normal_vectors|update_JxW_values;
        const QGauss<dim-1> rule(5);
        FESubfaceValues<dim> coarse(map,fe,rule,flags);
        FEFaceValues<dim> fine(map,fe,rule,flags);
        const auto &sol=this->get_solution();
        const FEValuesExtractors::Vector u(0);
        const FEValuesExtractors::Scalar p(dim);
        auto emit=[&](const auto &a, const std::string &key, int side)
        {
          std::vector<Tensor<1,dim>> uv(rule.size());
          std::vector<SymmetricTensor<2,dim>> e(rule.size());
          std::vector<double> pressure(rule.size());
          a[u].get_function_values(sol,uv);
          a[u].get_function_symmetric_gradients(sol,e);
          a[p].get_function_values(sol,pressure);
          for (unsigned int q=0;q<rule.size();++q)
            {
              const auto point=a.quadrature_point(q);
              const auto n=a.normal_vector(q);
              // Pinned manufactured HollowSphereMaterial with mmm=3.
              const auto traction=2*std::pow(point.norm(),4)*(e[q]*n)-pressure[q]*n;
              output << key << ' ' << side << ' ' << q << ' ' << a.JxW(q) << ' ' << pressure[q];
              for (unsigned int j=0;j<dim;++j) output << ' ' << point[j];
              for (unsigned int j=0;j<dim;++j) output << ' ' << n[j];
              for (unsigned int j=0;j<dim;++j) output << ' ' << uv[q][j];
              for (unsigned int j=0;j<dim;++j) output << ' ' << traction[j];
              output << '\n';
            }
        };
        for (const auto &cell : dh.active_cell_iterators())
          if (cell->is_locally_owned())
            for (const auto f : cell->face_indices())
              if (!cell->at_boundary(f) && cell->face(f)->has_children())
                {
                  const auto fn=cell->neighbor_of_neighbor(f);
                  for (unsigned int sub=0;sub<cell->face(f)->n_children();++sub)
                    {
                      const auto neighbor=cell->neighbor_child_on_subface(f,sub);
                      AssertThrow(!neighbor->is_artificial(),ExcMessage("Unowned interface support"));
                      const auto key=cell->id().to_string()+"/"+std::to_string(f)+"/"+std::to_string(sub)
                                     +"/"+neighbor->id().to_string()+"/"+std::to_string(fn);
                      coarse.reinit(cell,f,sub);
                      fine.reinit(neighbor,fn);
                      emit(coarse,key,0);
                      emit(fine,key,1);
                    }
                }
      }

    public:
      void initialize() override
      {
        auto &signals=this->get_signals();
        signals.pre_refinement_store_user_data.connect([this](auto &){state("before_transfer");});
        signals.post_refinement_load_user_data.connect([this](auto &){state("after_transfer");});
        signals.post_set_initial_state.connect([this](const auto &){state("reinitialization_"+std::to_string(initialization++));});
      }

      std::pair<std::string,std::string> execute(TableHandler &) override
      {
        AssertThrow(dim==3,ExcMessage("R29 observer is bound to the 3D shell"));
        affine();
        interfaces();
        return {"R29 adaptive observation:", "complete native constraints and coarse/fine sides"};
      }
    };
    ASPECT_REGISTER_POSTPROCESSOR(R29AMR,"arcana r29 amr","Read-only adaptive state, constraints and interface evidence.")
  }
}
