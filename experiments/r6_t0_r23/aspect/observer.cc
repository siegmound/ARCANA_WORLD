// Observe the native Picard solve before its pressure datum is imposed.
#include <aspect/simulator_access.h>
#include <aspect/simulator_signals.h>
#include <deal.II/lac/solver_control.h>
#include <fstream>
#include <iomanip>

namespace aspect
{
template <int dim> void r23_connect(SimulatorSignals<dim> &signals)
{
  signals.post_stokes_solver.connect([](const SimulatorAccess<dim> &sim,
                                       const unsigned int,
                                       const unsigned int,
                                       const SolverControl &,
                                       const SolverControl &expensive)
  {
    AssertThrow(Utilities::MPI::n_mpi_processes(sim.get_mpi_communicator()) == 1,
                ExcMessage("R23 scope requires one rank"));
    const auto id = std::to_string(sim.get_nonlinear_iteration());
    const auto prefix = sim.get_output_directory() + "r23_cycle_" + id;
    const auto &solution = sim.get_solution();
    const auto &matrix = sim.get_system_matrix();
    const auto &blocks = sim.introspection().block_indices;
    std::ofstream state(prefix + "_state.dat");
    std::ofstream coefficients(prefix + "_matrix.dat");
    state << std::scientific << std::setprecision(17);
    coefficients << std::scientific << std::setprecision(17);
    state << sim.get_timestep_number() << ' ' << sim.get_time() << ' '
          << sim.get_nonlinear_iteration() << ' ' << sim.get_pressure_scaling() << ' '
          << expensive.last_step() << ' ' << expensive.last_value() << ' '
          << expensive.tolerance() << '\n';
    for (const auto block : {blocks.velocities, blocks.pressure})
      for (unsigned int i = 0; i < solution.block(block).size(); ++i)
        state << solution.block(block)[i] << '\n';
    for (const auto i : {blocks.velocities, blocks.pressure})
      for (const auto j : {blocks.velocities, blocks.pressure})
        for (auto k = matrix.block(i,j).begin(); k != matrix.block(i,j).end(); ++k)
          if (k->value() != 0.)
            coefficients << i << ' ' << j << ' ' << k->row() << ' '
                         << k->column() << ' ' << k->value() << '\n';
    AssertThrow(state.good() && coefficients.good(), ExcMessage("R23 Stokes observer write failure"));
  });
}
ASPECT_REGISTER_SIGNALS_CONNECTOR(r23_connect<2>,r23_connect<3>)
}
