"""Compare forward EOS bracket inversion to the frozen native volume oracle."""
from local import Executor, Task
from setup import Path, save
from chemistry import Pool,NoBudget
from scipy.optimize import brentq
import json
import math
import sys


def invert(payload):
    name,p,brackets=payload
    T=2000
    pool=Pool("SLB_2024",NoBudget())
    m=pool.endmembers[name]
    m.set_state(p*1e9,T)
    native=None
    try:
        native=float(m.molar_volume)
    except Exception as exc:
        failure=str(exc)
    result={"name":name,"P_GPa":p,"native_volume":native}
    if native is None:
        result["native_error"]=failure
    if not brackets and native is not None:
        ratio=native/m.params["V_0"]
        brackets=[[ratio-.0025,None,ratio+.0025,None]]
    if len(brackets)!=1:
        return {**result,"status":"NO_UNIQUE_POSITIVE_KT_BRACKET"}
    lo,_,hi,_=brackets[0]
    method, params=m.method,m.params
    def residual(ratio):
        return method.pressure(T,ratio*params["V_0"],params)-p*1e9
    r=brentq(residual,lo,hi,xtol=1e-14,rtol=1e-13)
    volume=r*params["V_0"]
    kt=method.isothermal_bulk_modulus_reuss(p*1e9,T,volume,params)
    pressure_error=abs(residual(r))/(p*1e9)
    parity=abs(volume-native)/native if native else None
    passing=(volume>0 and kt>0 and math.isfinite(kt)
             and pressure_error<=1e-10 and (parity is None or parity<=1e-10))
    return {**result,"independent_volume":volume,"bulk_modulus_Pa":kt,
            "relative_pressure_residual":pressure_error,"relative_native_volume_parity":parity,
            "status":"DIAGNOSTIC_PASS" if passing else "FAIL"}


if __name__=="__main__":
    dest=Path(sys.argv[1])
    rows=json.loads((dest/"root_brackets.json").read_text())
    fail={x["P_GPa"]:x["failures"] for x in rows if x["T_K"]==2000}
    cases=[("coes",125,[]),("coes",150,fail[150]["coes"]["usable_sample_brackets"]),
           ("ab",125,fail[125]["ab"]["usable_sample_brackets"])]
    with Executor(invert,1,3,serial=True) as ex:
        result=[v for _,v in ex.map(Task(("inverse",k,p),(k,p,b)) for k,p,b in cases)]
    save(dest/"independent_volume.json",result)
