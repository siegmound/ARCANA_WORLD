"""Audit native ExoPlaSim restart records and matched continuation flux windows."""
import json
from pathlib import Path
import struct
import sys
import numpy as np

HERE = Path(__file__).resolve().parent

def restart(path):
    def record(stream):
        size, = struct.unpack("<i", stream.read(4))
        payload = stream.read(size)
        if size <= 0 or len(payload) != size or stream.read(4) != struct.pack("<i", size):
            raise ValueError(f"Bad Fortran restart record in {path}")
        return payload
    with path.open("rb") as stream:
        values = {}
        while stream.peek(1):
            ident = record(stream)
            name = ident.decode("ascii").strip()
            if len(ident) != 16 or name in values:
                raise ValueError(f"Duplicate or invalid restart key {name}")
            values[name] = record(stream)
    return values

def scalar(data, name):
    return struct.unpack("<i", data[name])[0]

def doubles(data, name):
    array = np.frombuffer(data[name], dtype="<f8")
    if not np.isfinite(array).all():
        raise ValueError(f"Nonfinite {name}")
    return array

def compare(a, b, tol, floor):
    integer = {"nstep", "naccuout", "nlat", "nlon", "nlev", "nrsp", "seed", "nlsoil",
               "naccuice", "naccuo", "nicec2d", "nlev_oce", "naccuoce", "naccua"}
    if set(a) != set(b):
        raise ValueError("Restart record inventory changed")
    result = {}
    for key in a:
        if key in integer:
            result[key] = {"exact": a[key] == b[key], "pass": a[key] == b[key]}
        else:
            x, y = doubles(a, key), doubles(b, key)
            rel = np.linalg.norm(x-y) / max(np.linalg.norm(x), floor)
            result[key] = {"exact": a[key] == b[key], "max_abs": float(np.max(np.abs(x-y))),
                           "rel_l2": float(rel), "pass": bool(rel <= tol)}
    return result

def endpoint(block, dsigma, pyfft, mean):
    shape = (32, 64)
    def spectrum(key, levels):
        coefficients = np.asfortranarray(doubles(block, key).reshape(levels, 506).T)
        grid = pyfft.sp2gp(coefficients, 32, 64, 21, 0)
        return np.roll(np.asarray(grid).T.reshape(levels, *shape), 32, axis=-1)
    ps = 100000 * np.exp(spectrum("sp", 1)[0])
    pressure_mass = ps/9.80665
    vapor = np.sum(spectrum("sq", 10) * dsigma[:, None, None], axis=0)*100000/9.80665
    q_liquid = doubles(block, "dql").reshape(10, *shape)
    liquid = np.sum(q_liquid * dsigma[:, None, None], axis=0) * pressure_mass
    if np.min(ps) < 85000 or np.max(ps) > 115000 or np.min(vapor) < -0.5:
        raise ValueError("Restart pressure/water transform outside frozen support")
    ice = doubles(block, "xicec").reshape(shape) * doubles(block, "xiced").reshape(shape) * 920
    snow = doubles(block, "xsnow").reshape(shape) * 1000
    slab = doubles(block, "ysst").reshape(shape)
    return {key: mean(array) for key,array in {
        "pressure_column_mass_kg_m2": pressure_mass, "vapor_kg_m2": vapor,
        "stored_cloud_liquid_proxy_kg_m2": liquid, "pressure_minus_vapor_kg_m2": pressure_mass - vapor,
        "ice_water_equivalent_kg_m2": ice, "snow_water_equivalent_kg_m2": snow,
        "ice_snow_fusion_relative_to_liquid_J_m2": -(ice+snow)*3.28e5,
        "mixed_layer_sensible_relative_27315_J_m2": (slab-273.15)*1030*4180*50}.items()}

def main(evidence, parent):
    from exoplasim import pyburn, pyfft
    contract = json.loads((HERE / "exo_contract.json").read_text())
    output = evidence / "exo_continue"
    cont = output / "continuous/model"
    src = parent / "exo_native_NEW01/MOST_EXP_crashed/MOST_REST.00000"
    a, b, c, initial = [restart(p) for p in (cont/"plasim_status", output/"split_a/model/plasim_status",
                                             output/"split_b/model/plasim_status", src)]
    clocks = {key: scalar(value, "nstep") for key,value in {"initial": initial, "continuous": a,"split_a": b,"split_b": c}.items()}
    assert (clocks["continuous"]-clocks["initial"], clocks["split_a"]-clocks["initial"],
            clocks["split_b"]-clocks["split_a"]) == (320,160,160)
    assert len(initial) == 185 and (scalar(initial,"nlat"),scalar(initial,"nlon"),scalar(initial,"nlev")) == (32,64,10)
    rules = contract["comparison"]
    parity = compare(a, c, rules["max_prognostic_relative_l2"], rules["absolute_floor"])
    raw = pyburn.readfile(str(cont / "plasim_output"))
    assert list(raw["time"]) == [159,319]
    assert np.allclose(raw["lon"], np.arange(64) * 5.625)
    nodes, gauss = np.polynomial.legendre.leggauss(32)
    order = np.argsort(raw["lat"])
    assert np.allclose(np.sin(np.deg2rad(raw["lat"][order])), nodes, atol=1e-6, rtol=0)
    # recover exact sigma layer thicknesses from native midpoint recurrence.
    edges = [0.]
    for level in raw["lev"]:
        edges.append(2*level-edges[-1])
    dsigma = np.diff(edges)
    if not (np.all(dsigma > 0) and abs(edges[-1]-1.) < 1e-6):
        raise ValueError("Native sigma levels")
    nat_gauss = np.empty_like(gauss)
    nat_gauss[order] = gauss/2
    def mean(value):
        return float(np.mean(value, axis=-1) @ nat_gauss)
    start, end = [endpoint(value, dsigma, pyfft, mean) for value in (initial,a)]
    delta = {key: end[key]-start[key] for key in start}
    def flux(code):
        value = raw[str(code)]
        if value.shape != (2,32,64) or not np.isfinite(value).all():
            raise ValueError(f"Unexpected native flux {code}")
        return mean(value.mean(axis=0))
    toa = flux(178)+flux(179)
    surface = flux(176)+flux(177)+flux(146)+flux(147)
    precip = (flux(142)+flux(143))*1000
    evap = -flux(182)*1000
    runoff = flux(160)*1000
    elapsed = 864000
    snap = pyburn.readfile(str(cont/"plasim_snapshot"))
    energy = {str(code): [mean(v) for v in snap[str(code)]]
              for code in range(360,388) if str(code) in snap
              and np.isfinite(snap[str(code)]).all()}
    body = {"clock_steps": clocks, "record_inventory_count": len(initial), "records": parity,
      "external_native_checkpoint_read_write": "PASS",
      "same_runtime_continuous_vs_segmented": "PASS" if all(v["pass"] for v in parity.values()) else "FAIL",
      "elapsed_s": elapsed, "instantaneous_endpoint_start": start, "instantaneous_endpoint_end": end,
      "endpoint_delta": delta, "dry_gas_proxy_relative_drift": delta["pressure_minus_vapor_kg_m2"]/start["pressure_minus_vapor_kg_m2"],
      "raw_flux_means": {"TOA_W_m2": toa, "surface_W_m2": surface, "atmospheric_net_W_m2": toa-surface,
                          "P_kg_m2_s": precip, "E_kg_m2_s": evap, "runoff_kg_m2_s": runoff},
      "atmospheric_vapor_plus_cloud_minus_E_minus_P_kg_m2":
          delta["vapor_kg_m2"]+delta["stored_cloud_liquid_proxy_kg_m2"]-(evap-precip)*elapsed,
      "surface_slab_ice_snow_minus_surface_W_m2":
          (delta["mixed_layer_sensible_relative_27315_J_m2"]+delta["ice_snow_fusion_relative_to_liquid_J_m2"])/elapsed-surface,
      "native_energy_diagnostic_samples": {"steps_zero_based": snap["time"], "codes": energy,
          "scope": "Native diagnostics are source-ordered process terms or state components. Snapshot timestamps are not the two restart endpoints; averaging these samples does not give a closed tendency."},
      "full_closure": {"mass": "UNBOUNDED", "water": "UNBOUNDED", "energy": "UNBOUNDED"},
      "limitations": ["The dry gas check is a pressure-minus-spectral-vapor proxy; cloud mass and numerical water correction require explicit ownership.",
          "Liquid water in the mixed ocean is prescribed and has no prognostic global mass in this configuration.",
          "Slab and sea ice energy proxies omit internal and external terms; P-E and runoff do not close a global oceanic stock.",
          "R20 regular output and R21 sampled diagnostics do not bind the exact atmospheric internal, potential and kinetic budgets at both endpoints."],
      "physical_ARCANA": False}
    with (output/"conservation.json").open("x") as stream:
        json.dump(body,stream,indent=2,allow_nan=False)

if __name__ == "__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
