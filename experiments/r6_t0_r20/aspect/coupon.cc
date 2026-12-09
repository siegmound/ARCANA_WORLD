// Compile the external interfaces without registering or executing an assembler.
#include <aspect/simulator/assemblers/interface.h>
#include <aspect/simulator_signals.h>
#include <deal.II/base/index_set.h>
#include <deal.II/lac/affine_constraints.h>
#include <petscsys.h>
#include <type_traits>

using Signals = aspect::SimulatorSignals<3>;
using Assemblers = aspect::Assemblers::Manager<3>;
static_assert(std::is_member_object_pointer_v<decltype(&Signals::set_assemblers)>);
static_assert(std::is_class_v<Assemblers>);

extern "C" PetscErrorCode arcana_r20_abi(PetscInt *major)
{
  const dealii::IndexSet owned(8);
  dealii::AffineConstraints<double> constraints(owned);
  constraints.close();
  return PetscGetVersionNumber(major, nullptr, nullptr, nullptr);
}
