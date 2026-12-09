"""Audit R21 PAPA endpoints, native boundary rates, and independent GSW readout."""
import json
from pathlib import Path
import sys
import numpy as np
from scipy.io import netcdf_file

HERE = Path(__file__).resolve().parent
UNITS = {"depth_m":"m", "thickness_m":"m", "theta_native_degC":"degC", "SP_native":"1",
         "SA_GSW_g_kg":"g kg-1", "CT_GSW_degC":"degC", "in_situ_GSW_degC":"degC",
         "p_GSW_dbar":"dbar", "rho_GSW_kg_m3":"kg m-3"}

def dataset(path):
    with netcdf_file(path, "r", mmap=False) as handle:
        return ({key: np.array(var.data) for key,var in handle.variables.items()},
                {key: getattr(var,"units",b"").decode() for key,var in handle.variables.items()})

def main(target, evidence, *, exact=False):
    import gsw
    if gsw.__version__ != "3.6.23":
        raise ValueError("Wrong GSW runtime")
    scope = json.loads((HERE/"papa_contract.json").read_text())
    run = evidence/("nemo_run_NEW03" if exact else "nemo_run_NEW02")
    restart = dataset(run/"C1D_PAPA_00000240_restart.nc")[0]
    mesh = dataset(run/"mesh_mask.nc")[0]
    in0 = dataset(run/"init_PAPASTATION_m06d15.nc")[0]
    flux, meta = dataset(evidence/("papa_1ts_native_terms.nc" if exact else "papa_1ts_readback.nc"))
    daily = dataset(evidence/("papa_grid_T_native_terms.nc" if exact else "papa_grid_T_readback.nc"))[0]
    dt = scope["step_s"]
    span = scope["duration_s"]
    wet = mesh["tmask"].ravel().astype(bool)
    lon, lat = float(mesh["glamt"].item()), float(mesh["gphit"].item())
    if (int(restart["kt"])!=240 or float(restart["rdt"])!=dt or wet.sum()!=66 or
        tuple(flux["theta_native"].shape)!=(240,75,1,1) or
        not np.all(np.diff(flux["time_counter"])==dt) or
        float(flux["time_counter"][-1]-flux["time_counter"][0]+dt)!=span or
        float(np.diff(daily["time_centered_bounds"]).item())!=span):
        raise ValueError("NEMO clocks or native support")
    checks = {"theta_native":"degC","SP_native":"1e-3","freshwater_out":"kg/m2/s",
              "heat_non_solar_in":"W/m2","heat_solar_in":"W/m2","surface_salt_flux":"g/m2/s"}
    for field, unit in checks.items():
        if meta[field] != unit or not np.isfinite(flux[field]).all() or abs(flux[field]).max()>1e19:
            raise ValueError(f"NEMO field and units {field}: {meta[field]}")
    if not (np.all(in0["votemper"] == in0["votemper"][:,:,1:2,1:2]) and
            np.all(in0["vosaline"] == in0["vosaline"][:,:,1:2,1:2])):
        raise ValueError("Input PAPA halos differ")
    initial_T, initial_S = [in0[f][0,wet,1,1] for f in ("votemper","vosaline")]
    final_T, final_S = [restart[f].ravel()[wet] for f in ("tn","sn")]
    dz = mesh["e3t_0"].ravel()[wet]
    depth = mesh["gdept_0"].ravel()[wet]
    rho0, cp = 1026.,3991.86795711963
    if (not np.all(np.diff(depth)>0) or not np.all(dz>0) or
        not np.allclose(flux["thickness"][:,:,0,0][:,wet],dz,atol=1e-5,rtol=1e-7)):
        raise ValueError("NEMO depth/thickness identity")
    E,Q,R,FX = [flux[k].ravel().astype(float) for k in ("freshwater_out","heat_non_solar_in","heat_solar_in","surface_salt_flux")]
    prev_T = np.r_[initial_T[0],flux["theta_native"][:-1,0,0,0]]
    prev_S = np.r_[initial_S[0],flux["SP_native"][:-1,0,0,0]]
    flux_T, flux_S = E*prev_T, E*prev_S
    restart_parity = None
    if exact:
        prior = dataset(evidence/"nemo_run_NEW02/C1D_PAPA_00000240_restart.nc")[0]
        restart_parity = set(prior) == set(restart) and all(np.array_equal(val,restart[k]) for k,val in prior.items())
        if not restart_parity:
            raise ValueError("Diagnostic-only NEMO run changed native restart values")
        if meta["water_x_theta"] != "kg*degC/m2/s" or meta["water_x_SP"] != "kg*1e-3/m2/s":
            raise ValueError("NEMO virtual term unit binding")
        flux_T, flux_S = (flux[k].ravel().astype(float) for k in ("water_x_theta","water_x_SP"))
    def sbc_integral(values):
        return float(np.sum(np.r_[values[0], 0.5*(values[1:]+values[:-1])])*dt)
    dH = float((final_T-initial_T) @ dz *cp*rho0)
    dS = float((final_S-initial_S) @ dz)
    heat_in = sbc_integral(Q+flux_T*cp)+float(np.sum(R)*dt)
    salt_in = sbc_integral((FX+flux_S)/rho0)
    fw_out = float(np.sum(E)*dt)
    fw_ssh = float(restart["sshn"].item()*rho0)
    h_err = (dH-heat_in)/span
    s_err = dS-salt_in
    w_err = fw_ssh+fw_out
    tol = scope["balance_rules"]
    columns = {"depth_m":depth, "thickness_m":dz, "theta_native_degC":final_T, "SP_native":final_S}
    p = gsw.p_from_z(-depth,lat)
    # PAPA is a geographical external observation. The terrestrial Atlantic/Pacific
    # salinity anomaly atlas is used on this benchmark lineage only.
    sa = gsw.SA_from_SP(final_S,p,lon,lat)
    ct = gsw.CT_from_pt(sa,final_T)
    columns.update(p_GSW_dbar=p,SA_GSW_g_kg=sa,CT_GSW_degC=ct,
                   in_situ_GSW_degC=gsw.t_from_CT(sa,ct,p),rho_GSW_kg_m3=gsw.rho(sa,ct,p))
    if not np.all(np.isfinite(list(columns.values()))):
        raise ValueError("NEMO/GSW nonfinite")
    report = {"variables":{k:v.tolist() for k,v in columns.items()},
       "diagnostics":{"kt":240, "clock_noleap_seconds":flux["time_counter"].tolist(),"window_s":span,
         "geometry":{"lon":lon,"lat":lat,"wet_levels":int(wet.sum()),"native_levels":len(wet),"depth_sum_m":float(dz.sum())},
         "heat":{"inventory_start_J_m2":float(initial_T @ dz*cp*rho0),"inventory_end_J_m2":float(final_T @ dz*cp*rho0),
                 "surface_plus_virtual_J_m2":heat_in,"residual_W_m2":h_err,"pass_scoped":abs(h_err)<=tol["heat_residual_W_m2"]},
         "freshwater":{"upward_integral_kg_m2":fw_out,"linear_SSH_equivalent_kg_m2":fw_ssh,
                       "residual_kg_m2":w_err,"pass_scoped":abs(w_err)<=tol["freshwater_residual_kg_m2"]},
         "salt":{"inventory_start_SP_m":float(initial_S @ dz),"inventory_end_SP_m":float(final_S @ dz),
                 "expected_tracer_flux_SP_m":salt_in,"residual_SP_m":s_err,"pass_scoped":abs(s_err)<=tol["salt_residual_PSUm"]},
         "qualification":"HEAT_PROXY_AND_SSH_PASS_SALT_CLOSURE_FAIL" if abs(s_err)>tol["salt_residual_PSUm"] else "SCOPED_THREE_BUDGETS_PASS",
         "virtual_flux_mode":"NATIVE_EMP_PRODUCTS" if exact else "ADJACENT_XIOS_TS_PROXY",
         "diagnostic_only_restart_exact":restart_parity,
         "limitations":["The linear free surface has fixed wet thickness; SSH is a freshwater-equivalent diagnostic, not another reservoir.",
             "The audit uses startup Euler plus adjacent averaging for the direct tracer terms; full time-level and filter storage are outside the surface ledger.",
             "Native instantaneous last XIOS transport sample and double restart are distinct.",
             "GSW uses its reference pressure/depth and terrestrial atlas for the external PAPA profile. NEMO continues to evolve EOS80 potential temperature and practical salinity."],
         "native_1ts_vs_restart_max_theta_degC":float(np.max(abs(flux["theta_native"][-1,wet,0,0]-final_T))),
         "gsw_version":gsw.__version__, "R19_conversions_reused":18, "R16_inversions_repeated":0,
         "physical_ARCANA":False}}
    target.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")

if __name__ == "__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:3]), exact="--native-terms" in sys.argv[3:])
