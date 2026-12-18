from pathlib import Path
import sys
from run_r44 import unpack,execute_trials
from restart_writer import RestartWriter
from run_r41 import read, MODES
from guard_audit import paths
from endpoint_diagnostic import PreciseProjectedCentennial
from native_return import install
from run_r41 import step_twice
root=Path(sys.argv[1]);result=read(root/"result.json")
writer=RestartWriter(root/"archive",readonly=True)
state=unpack(writer,result["final_checkpoint"],"upper_viscosity")
writer.close()
r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
r42,_=paths("R42","R6_T0_P1R42_20261218_NEW01","r42-fair.tar.zst")
model=PreciseProjectedCentennial(r40/"phase_reference",r40/"prestress_volume16")
install(r42/"return_kernel.so",8)
step_twice(model,state,result["next_guard_s"]-result["clock_s"],MODES["upper_viscosity"])
