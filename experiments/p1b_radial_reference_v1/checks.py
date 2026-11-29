"""Fail-closed scientific input and conservation gates shared by tests/delivery."""
import math
from pathlib import Path
from acquire import sha
class GateError(ValueError):pass
def require(condition,reason):
 if not condition:raise GateError(reason)
def inputs(units,source,pin,layers,bulk,reservoirs):
 require(units=={'P':'Pa','rho':'kg/m^3','T':'K','r':'m'},'UNIT_CONTRACT')
 require(Path(source).is_file() and sha(Path(source))==pin,'SOURCE_BINDING')
 require(all(layers[i]<layers[i+1] for i in range(len(layers)-1)) and layers[0]==0,'LAYER_ORDER')
 require(abs(sum(reservoirs)-bulk)<=1e-10*abs(bulk),'RESERVOIR_CONSERVATION')
def conservation(mass,reference,K,interface_jump,Pscale):
 require(K>0 and math.isfinite(K),'COMPRESSIBILITY')
 require(abs(mass/reference-1)<=1e-6,'MASS_CONSERVATION')
 require(abs(interface_jump)/Pscale<=1e-9,'INTERFACE_PRESSURE')
