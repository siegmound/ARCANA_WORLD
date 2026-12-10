"""Independent native Euler/leapfrog/Asselin column-integral reconstruction."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.io import netcdf_file
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import sealed

MANIFEST="839eb515271145be5f61bee335bc23291ab78903ca36905062455d813a07d64a"

def data(root,name):
    f=sealed(root,name,MANIFEST)
    with netcdf_file(f,"r",mmap=False) as ds:
        return {k:np.array(v.data) for k,v in ds.variables.items()}

def integrate(force,dt,alpha):
    # Work in anomalies so the large initial integral never enters the recurrence.
    before,now=0.,dt*force[0]
    for previous,current in zip(force[:-1],force[1:],strict=True):
        after=before+dt*(previous+current)
        before,now=now+alpha*(after-2*now+before),after
    return before,now

def main(root,out):
    base="nemo_run_NEW03/"
    mesh=data(root,base+"mesh_mask.nc")
    wet=mesh["tmask"].ravel().astype(bool)
    dz=mesh["e3t_0"].ravel()[wet]
    init=data(root,base+"init_PAPASTATION_m06d15.nc")["vosaline"][0,wet,1,1]
    end=data(root,base+"C1D_PAPA_00000240_restart.nc")
    flux=data(root,"papa_1ts_native_terms.nc")
    log=sealed(root,base+"ocean.output",MANIFEST).read_text()
    if not all(s in log for s in ("0.10000000000000001","ln_linssh   =  T")):
        raise ValueError("Native time-level setting unverified")
    dt=float(end["rdt"]); alpha=.1
    clock=flux["time_counter"]
    assert np.all(np.diff(clock)==360) and dt==360 and len(clock)==240 and int(end["kt"])==240 and wet.sum()==66
    # Surface flux is zero in this no-freezing case. NEMO transports SP as a tracer,
    # with a virtual freshwater term native to its fixed thickness discretization.
    fx=flux["surface_salt_flux"].ravel().astype(float)
    if np.any(fx):
        raise ValueError("Nonzero real surface salt flux in the sealed case")
    force=flux["water_x_SP"].ravel().astype(float)/1026.
    reconstructed=integrate(force,dt,alpha)
    measured=tuple(float((end[k].ravel()[wet]-init)@dz) for k in ("sb","sn"))
    residual=tuple(a-b for a,b in zip(measured,reconstructed))
    simple=dt*(force[0]+np.sum((force[1:]+force[:-1])*.5))
    result={"method":"Initial reference from read T/S; native virtual flux; Euler startup and prescribed leapfrog/Asselin recurrence without fitting",
            "dt_s":dt,"alpha":alpha,"before_now_reconstructed_SP_m":reconstructed,"before_now_restart_SP_m":measured,
            "before_now_residual_SP_m":residual,"native_threshold_SP_m":1e-4,
            "PASS":bool(max(map(abs,residual))<=1e-4),"time_levels_correction_to_R21_SP_m":reconstructed[1]-simple,
            "historical_R21":{"verdict":"FAIL","residual_SP_m":.00014280731930327306},
            "new_NEMO_runs":0,"physical_salt_mass":"UNQUALIFIED","scope":"Fixed wet column linear free surface; native SP tracer integral only."}
    with out.open("x") as stream:json.dump(result,stream,indent=2)

if __name__=="__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
