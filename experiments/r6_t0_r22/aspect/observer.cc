// Observe the untouched native matrix-based Stokes cell and physical face assembly.
#include <aspect/simulator/assemblers/interface.h>
#include <aspect/simulator_signals.h>
#include <aspect/simulator_access.h>
#include <deal.II/base/mpi.h>
#include <fstream>
#include <iomanip>
#include <mutex>

namespace aspect
{
template <int dim> class R22Observer : public Assemblers::Interface<dim>
{
public:
  R22Observer(const std::string &filename, const bool face) : stream(filename), face(face)
  {
    AssertThrow(stream.good(), ExcMessage("R22 cannot open assembly shard"));
    stream << std::setprecision(17);
  }

  void execute(internal::Assembly::Scratch::ScratchBase<dim> &s,
               internal::Assembly::CopyData::CopyDataBase<dim> &d) const override
  {
    const auto &scratch = dynamic_cast<const internal::Assembly::Scratch::StokesSystem<dim> &>(s);
    const auto &copy = dynamic_cast<const internal::Assembly::CopyData::StokesSystem<dim> &>(d);
    std::lock_guard<std::mutex> guard(mutex);
    const auto cell = scratch.finite_element_values.get_cell();
    AssertThrow(cell->is_locally_owned(), ExcMessage("R22 invalid assembly owner"));
    stream << (face ? "face " : "cell ") << cell->id().to_string() << ' ' << copy.local_rhs.size();
    for (auto i : copy.local_dof_indices)
      stream << ' ' << i;
    for (unsigned i=0; i<copy.local_rhs.size(); ++i)
      stream << ' ' << copy.local_rhs[i];
    for (unsigned i=0; i<copy.local_matrix.m(); ++i)
      for (unsigned j=0; j<copy.local_matrix.n(); ++j)
        stream << ' ' << copy.local_matrix(i,j);
    stream << '\n';
  }
private:
  mutable std::ofstream stream;
  mutable std::mutex mutex;
  const bool face;
};

template <int dim> void r22_connect(SimulatorSignals<dim> &signals)
{
  signals.set_assemblers.connect([](const SimulatorAccess<dim> &sim, Assemblers::Manager<dim> &manager) {
    const auto rank = Utilities::MPI::this_mpi_process(sim.get_mpi_communicator());
    const auto prefix = sim.get_output_directory() + "r22_" + std::to_string(rank);
    std::ofstream marker(prefix + "_registration.dat");
    marker << manager.stokes_system.size() << ' ' << manager.stokes_system_on_boundary_face.size() << '\n';
    AssertThrow(!manager.stokes_system.empty(), ExcMessage("R22 requires matrix-based Stokes assembly"));
    manager.stokes_system.emplace_back(std::make_unique<R22Observer<dim>>(prefix + "_cells.dat",false));
  });
}
ASPECT_REGISTER_SIGNALS_CONNECTOR(r22_connect<2>,r22_connect<3>)
}
