"""Audit supported finite-duration native stores and applied stage observations."""
from pathlib import Path
import struct
import sys

import numpy as np

from identity import WORK, read, sha, write

from temporal_audit import restart, scalar

HEADER=struct.Struct("<5i")
METADATA=struct.Struct("<5d3i")


def read_floats(fd,n):
    raw=fd.read(8*n)
    assert len(raw)==8*n
    values=np.frombuffer(raw,"<f8")
    assert np.isfinite(values).all()
    return values


def instrument_parity(control,variant):
    names=("MOST.00002","MOST_SNAP.00002","MOST_REST.00002","plasim_restart",
           "annualweather","ice_output","ocean_output","lsm","persist","weathering.pso")
    parity={}
    for name in names:
        a,b=control/"model"/name,variant/"model"/name
        if a.is_file() or b.is_file():
            assert a.is_file() and b.is_file()
            parity[name]=sha(a)==sha(b)
    assert sha(control/"endpoint.bin")==sha(variant/"endpoint.bin")
    assert sha(control/"initial.bin")==sha(variant/"initial.bin")
    assert all(parity.values())
    return parity


def observations(path):
    history={}
    parity_clock=[]
    for phase in (1,2,3):
        history[phase]=[]
    stores=[]
    tendency_ratios=[]
    meta=None
    with path.open("rb") as stream:
        for clock in range(23040,23201):
            for phase in ((0,) if clock==23200 else range(4)):
                step,stage,n_cell,n_level,n_slab=HEADER.unpack(stream.read(HEADER.size))
                assert (step,stage,n_cell,n_level)==(clock,phase,2048,10) and 1<=n_slab<=10
                parity_clock.append((step,stage))
                if phase==0:
                    dt,grav,cp,kap,ocean_dt,active,linked,flux_corr=METADATA.unpack(stream.read(METADATA.size))
                    sigma=read_floats(stream,n_level)
                    weight=read_floats(stream,32)
                    assert 0<kap<1 and np.isclose(sigma.sum(),1,atol=1e-12,rtol=0)
                    assert np.allclose(weight,np.polynomial.legendre.leggauss(32)[1],rtol=0,atol=1e-12)
                    now=(dt,grav,cp,kap,ocean_dt,active,linked,flux_corr,tuple(sigma),tuple(weight))
                    if meta is not None:
                        assert now==meta
                    meta=now
                    pressure=read_floats(stream,n_cell)
                    air=read_floats(stream,5*n_level*n_cell).reshape((5,n_level,n_cell))
                    land,soil,snow,ice_area,ice,snow_ice=read_floats(stream,6*n_cell).reshape(6,n_cell)
                    sst,layer_m=read_floats(stream,2*n_slab*n_cell).reshape(2,n_slab,n_cell)
                    assert np.all(land==0) and np.all(layer_m>0) and np.min(pressure)>0
                    mass=pressure[None,:]/grav*sigma[:,None]
                    def avg(v):
                        return float(weight@v.reshape(32,64).mean(axis=1)/2)
                    q,liquid,temp,u,v=air
                    frozen_ice=920*avg(ice_area*ice)
                    frozen_snow=1000*avg(ice_area*snow_ice)
                    stores.append({"sea_ice_and_snow_fusion_relative_to_liquid_J_m2":-3.28e5*(frozen_ice+frozen_snow),
                        "vapor_kg_m2":avg(np.sum(q*mass,axis=0)),
                        "snapshot_cloud_liquid_proxy_kg_m2":avg(np.sum(liquid*mass,axis=0)),
                        "dry_sensible_reference_27315_J_m2":avg(np.sum(cp*(1-kap)*(temp-273.15)*(1-q)*mass,axis=0)),
                        "kinetic_J_m2":avg(np.sum(.5*(u*u+v*v)*mass,axis=0)),
                        "land_soil_water_kg_m2":1000*avg(land*soil),
                        "land_snow_water_kg_m2":1000*avg(land*snow),
                        "sea_ice_water_equivalent_kg_m2":frozen_ice,
                        "sea_snow_water_equivalent_kg_m2":frozen_snow,
                        "slab_sensible_reference_27315_J_m2":avg(np.sum(1030*4180*(sst-273.15)*layer_m,axis=0))})
                elif phase==1:
                    data=read_floats(stream,3*n_cell).reshape(3,n_cell)
                    history[phase].append([avg(v) for v in data])
                elif phase==2:
                    rates=read_floats(stream,3*n_cell).reshape(3,n_cell)
                    qdot=read_floats(stream,n_level*n_cell).reshape(n_level,n_cell)
                    history[phase].append([avg(v) for v in rates])
                    tendency_ratios.append(avg(np.sum(qdot*mass,axis=0)))
                else:
                    data=read_floats(stream,40*n_cell).reshape(40,n_cell)
                    history[phase].append([avg(v) for v in data])
        assert not stream.read(1)
    assert meta[:1]==(2700.,) and meta[5:7]==(1,0) and len(stores)==161
    return stores,history,meta,tendency_ratios


def audit():
    control=WORK/"temporal_annual1"
    traced=WORK/"budget_trace_annual1"
    for case in (control,traced):
        assert read(case/"RUN_EXIT.json")["exit_code"]==0 and scalar(restart(case/"endpoint.bin"),"nstep")==34560
    parity=instrument_parity(control,traced)
    trace=traced/"model/r30_budget.bin"
    stores,history,meta,net_qdot=observations(trace)
    dt,_,_,_,dt_mix,active,linked,corr,*_=meta
    stage=[np.sum(history[i],axis=0)*dt for i in range(1,4)]
    ev,sh,lh=stage[0]
    large,conv,snowfall=stage[1]
    sw,lw,sws,lws,runoff,oce,deep,restore,hdiff,vdiff,pme,roff,*energy=stage[2]
    energy=(np.asarray(energy)/dt/160).tolist()
    delta={k:stores[-1][k]-stores[0][k] for k in stores[0]}
    ep=-1000*(ev+large+conv)
    slab_heat=(oce+deep)*dt_mix/dt
    return {"verdict":{"water":"PARTIAL_REPRESENTED_STORES_AND_FLUX_STAGES_GLOBAL_UNBOUNDED",
                       "energy":"PARTIAL_REPRESENTED_STORES_AND_FLUX_STAGES_GLOBAL_UNBOUNDED"},
        "provider":"R29 corrected ExoPlaSim 3.4.2 + R30 observation-equivalent build",
        "control_equivalence":parity,"trace_sha256":sha(trace),"native_trace_steps":[23040,23200],
        "elapsed_seconds":int(160*dt),"observed_phase_records":641,
        "subset":"T21 L10 external aquaplanet, Gaussian area-weighted global means; state at pre-flux stage.",
        "water":{"start":{k:v for k,v in stores[0].items() if "kg_m2" in k},
                 "end":{k:v for k,v in stores[-1].items() if "kg_m2" in k},
                 "stage_integrals_kg_m2":{"evap_positive_up":float(-ev*1000),"precip_including_snow":float((large+conv)*1000),
                    "snowfall_included_in_precip":float(snowfall*1000),"runoff_diagnostic":float(runoff*1000),
                    "ocean_P_minus_E":float(pme*1000),"ocean_runoff_input":float(roff*1000),
                    "cumulative_post_rain_humidity_tendency_diagnostic":float(sum(net_qdot)*dt)},
                 "vapor_plus_cloud_proxy_minus_E_minus_P_kg_m2":float(delta["vapor_kg_m2"]+delta["snapshot_cloud_liquid_proxy_kg_m2"]-ep),
                 "unrepresented":["Prognostic liquid ocean water mass (interactive thermal slab and NLSG=0)",
                    "Complete atmospheric source/evolution correction at exact integration phases", "Dedicated prognostic atmospheric condensate inventory"]},
        "energy":{"start":{k:v for k,v in stores[0].items() if "J_m2" in k},
                  "end":{k:v for k,v in stores[-1].items() if "J_m2" in k},
                  "native_stage_integrals_J_m2":{"TOA_shortwave":float(sw),"TOA_longwave":float(lw),
                    "surface_shortwave":float(sws),"surface_longwave":float(lws),"sensible_native_sign":float(sh),
                    "latent_native_sign":float(lh),"ocean_heat_input":float(oce*dt_mix/dt),
                    "ocean_deep_heat_input":float(deep*dt_mix/dt),"ocean_flux_correction_diagnostic":float(restore*dt_mix/dt),
                    "horizontal_diffusion_diagnostic":float(hdiff*dt_mix/dt),"vertical_diffusion_diagnostic":float(vdiff*dt_mix/dt)},
                  "native_energy_diagnostic_means_01_to_28":energy,
                  "slab_sensible_minus_main_heat_inputs_J_m2":float(delta["slab_sensible_reference_27315_J_m2"]-slab_heat),
                  "unclosed":["Independent atmospheric gravitational and full moist internal energy",
                    "Sea ice and snow phase/heat exchange and freeze corrections at exact endpoints",
                    "Mechanical work and all dissipation/filter contributions","Unambiguous complete external boundary sum"],
                  "accounting":"TOA and surface sums are separate supports. Internal latent, sensible and ocean interface terms are not added to external TOA. Diagnostic residuals carry no closure verdict."},
        "precision":"binary64 native streams; scientific observability verified by exact control hashes",
        "physical_discrepancy_acceptance":None,"physical_authority":False}


if __name__=="__main__":
    write(Path(sys.argv[1]),audit())
