"""Calendar and field semantics for the frozen ExoPlaSim aquaplanet."""
from pathlib import Path
import json
import sys
import numpy as np

# Pyburn codes; signs for evaporation and energy follow fluxmod/radmod/outmod.
NATIVE = {
    "134": "ps", "139": "ts", "142": "prl", "143": "prc", "146": "hfss", "147": "hfls",
    "131": "ua", "132": "va", "160": "mrro", "164": "clt", "167": "tas",
    "172": "lsm", "176": "rss", "177": "rls", "178": "rst", "179": "rlut",
    "180": "tauu", "181": "tauv", "182": "evap", "230": "prw",
}
UNITS = {
    "air_2m_K": "K", "surface_skin_K": "K", "pressure_Pa": "Pa", "precipitation_mm": "mm",
    "evaporation_up_mm": "mm", "runoff_mm": "mm", "cloud_fraction": "1",
    "east_lowest_sigma": "m s-1", "north_lowest_sigma": "m s-1", "surface_net_SW": "W m-2",
    "surface_net_LW": "W m-2", "toa_net_SW": "W m-2", "toa_net_LW": "W m-2",
    "surface_sensible_down": "W m-2", "surface_latent_down": "W m-2",
    "surface_net_down": "W m-2", "surface_east_stress": "Pa", "surface_north_stress": "Pa",
    "column_water_vapor": "kg m-2",
}
SHAPE = (12, 32, 64)

def from_native(data):
    lon = np.asarray(data["lon"], dtype=float)
    lat = np.asarray(data["lat"], dtype=float)
    steps = np.asarray(data["time"], dtype=int)
    nodes, gauss = np.polynomial.legendre.leggauss(32)
    order = np.argsort(lat)
    if (not np.allclose(lon, np.arange(64) * 5.625) or
            not np.allclose(np.sin(np.deg2rad(lat[order])), nodes, atol=1e-6, rtol=0)):
        raise ValueError("Unexpected native Gaussian coordinates")
    expected = 160 * np.arange(1, 73)
    if not (np.array_equal(steps, expected - 1) or np.array_equal(steps, expected)):
        raise ValueError(f"Native five-day interval coverage failed: {steps.tolist()}")
    month_s = 6 * 160 * 45 * 60
    fields = {}
    for key in NATIVE.values():
        native = np.asarray(data[key], dtype=float)
        if key in {"ua", "va"}:
            if native.shape != (72, 10, 32, 64):
                raise ValueError(f"Unexpected vertical wind grid: {native.shape}")
            native = native[:, -1]
        if native.shape != (72, 32, 64) or not np.isfinite(native).all():
            raise ValueError(f"Invalid native field {key}: {native.shape}")
        fields[key] = native[:, order, :].reshape(12, 6, 32, 64).mean(axis=1)
    f = fields
    flux = f["rss"] + f["rls"] + f["hfss"] + f["hfls"]
    columns = dict(air_2m_K=f["tas"], surface_skin_K=f["ts"], pressure_Pa=100*f["ps"],
        precipitation_mm=1000*month_s*(f["prl"]+f["prc"]), evaporation_up_mm=-1000*month_s*f["evap"],
        runoff_mm=1000*month_s*f["mrro"], cloud_fraction=f["clt"], east_lowest_sigma=f["ua"], north_lowest_sigma=f["va"],
        surface_net_SW=f["rss"], surface_net_LW=f["rls"], toa_net_SW=f["rst"], toa_net_LW=f["rlut"],
        surface_sensible_down=f["hfss"], surface_latent_down=f["hfls"], surface_net_down=flux,
        surface_east_stress=f["tauu"], surface_north_stress=f["tauv"], column_water_vapor=f["prw"])
    if (np.max(abs(f["lsm"])) > 1e-6 or np.min(columns["pressure_Pa"]) <= 0 or
            np.min(f["clt"]) < -1e-6 or np.max(f["clt"]) > 1.000001 or
            min(np.min(f["ts"]), np.min(f["tas"])) < 150 or max(np.max(f["ts"]), np.max(f["tas"])) > 350):
        raise ValueError("Aquaplanet field admissibility")
    def mean(value):
        return np.sum(value.mean(axis=-1)*gauss/2, axis=-1).tolist()
    toa = f["rst"] + f["rlut"]
    mass = np.asarray(mean(columns["pressure_Pa"])) * (4*np.pi*6371220.**2/9.80665)
    diagnostic = {
        "native_steps": steps.tolist(), "output_interval_steps": 160, "timestep_s": 2700,
        "month_interval_s": month_s, "calendar": "360_day", "global_field_means": {k: mean(v) for k,v in columns.items()},
        "wind_height": "Lowest native sigma level, reconstructed by Pyburn from divergence/vorticity; 10 m wind absent",
        "wind_sigma": float(data["lev"][-1]), "column_mass_proxy_kg": mass.tolist(), "mass_proxy_peak_to_peak_relative": float(np.ptp(mass)/mass.mean()),
        "toa_net_W_m2": mean(toa), "surface_net_W_m2": mean(flux), "atmospheric_net_W_m2": mean(toa-flux),
        "annual_TOA_net_W_m2": float(np.mean(mean(toa))),
        "annual_surface_net_W_m2": float(np.mean(mean(flux))),
        "annual_atmospheric_net_W_m2": float(np.mean(mean(toa-flux))),
        "P_minus_E_mm_per_month": mean(columns["precipitation_mm"]-columns["evaporation_up_mm"]),
        "full_mass_energy_water_closure": "UNBOUNDED_WITHOUT_ENDPOINT_STOCKS_AND_INTERNAL_TERMS",
        "equilibrium": False,
    }
    return columns, lat[order], lon, gauss, diagnostic

def main(target, raw):
    from exoplasim import pyburn
    parent = target.parent
    native = parent / "native_intervals.npz"
    pyburn.postprocess(str(raw), str(native), logfile=str(parent / "pyburn.log"),
                       variables=list(NATIVE), times=None, timeaverage=False, interpolatetimes=False)
    with np.load(native, allow_pickle=False) as data:
        fields, lat, lon, gauss, diagnostic = from_native(data)
    np.savez_compressed(parent / "monthly.npz", lat=lat, lon=lon, gaussian_weights=gauss, **fields)
    columns = {key: value.reshape(12, -1).T.tolist() for key,value in fields.items()}
    target.write_text(json.dumps({"variables": columns, "diagnostics": diagnostic}, allow_nan=False, separators=(",", ":")))

if __name__ == "__main__":
    main(*(Path(value).resolve() for value in sys.argv[1:]))
