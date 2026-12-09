"""Process and validate two native flux windows with the fixed NPZ fallback."""
import json
from pathlib import Path
import shutil
import sys
import types
import numpy as np
from exo_wrapper import install

CODES = {"134":"ps","139":"ts","142":"prl","143":"prc","146":"hfss","147":"hfls",
         "160":"mrro","164":"clt","167":"tas","176":"rss","177":"rls","178":"rst",
         "179":"rlut","182":"evap"}
UNITS = {"pressure_Pa":"Pa","skin_K":"K","air_2m_K":"K","precip_mm":"mm","evap_up_mm":"mm",
         "runoff_mm":"mm","cloud_fraction":"1","surface_net_down":"W m-2","toa_net_down":"W m-2"}
NATIVE_UNITS = {"ps":"hPa","ts":"K","tas":"K","prl":"m s-1","prc":"m s-1",
                "hfss":"W m-2","hfls":"W m-2","mrro":"m s-1","clt":"1","rss":"W m-2",
                "rls":"W m-2","rst":"W m-2","rlut":"W m-2","evap":"m s-1"}

def unpack(dataset, metadata):
    order = np.argsort(dataset["lat"])
    nodes, gauss = np.polynomial.legendre.leggauss(32)
    if (set(dataset.files) != set(CODES.values()) | {"lat","lon","lev","levp","time"} or
        tuple(dataset["time"]) != (159,319) or
        not np.allclose(dataset["lon"], np.arange(64) * 5.625) or
        not np.allclose(np.sin(np.deg2rad(dataset["lat"][order])), nodes, atol=1e-6, rtol=0)):
        raise ValueError("Unexpected ExoPlaSim field identity or axis")
    native = {}
    for key in CODES.values():
        native[key] = dataset[key][:,order,:].astype(float)
        attributes = metadata[key].astype(str)
        if (native[key].shape != (2,32,64) or not np.isfinite(native[key]).all() or
                attributes[0] != key or attributes[2] != NATIVE_UNITS[key] or
                attributes[-1] != "time/lat/lon"):
            raise ValueError(f"Native ExoPlaSim semantic binding changed: {key}: {attributes}")
    f = native
    dt = 432000.
    arrays = {"pressure_Pa": f["ps"]*100,"skin_K": f["ts"],"air_2m_K": f["tas"],
              "precip_mm": (f["prl"]+f["prc"])*dt*1000,"evap_up_mm": -f["evap"]*dt*1000,
              "runoff_mm":f["mrro"]*dt*1000,"cloud_fraction":f["clt"],
              "surface_net_down":f["hfss"]+f["hfls"]+f["rss"]+f["rls"],
              "toa_net_down":f["rst"]+f["rlut"]}
    return arrays, dataset["lat"][order], dataset["lon"], gauss

def main(target, raw):
    import exoplasim
    from exoplasim import pyburn
    install(exoplasim)
    work = target.parent
    staged = work/"MOST.00000"
    shutil.copyfile(raw,staged)
    archive = work/"MOST.00000.npz"
    called = []
    def postprocess(filename, _config, *, crashifbroken):
        if filename != str(staged) or crashifbroken:
            raise ValueError(f"NPZ fallback requested the wrong raw name: {filename}")
        called.append(filename)
        pyburn.postprocess(filename,str(archive),logfile=str(work/"pyburn.log"),
                           variables=list(CODES),times=None,timeaverage=False,interpolatetimes=False)
        return 1
    instance = types.SimpleNamespace(workdir=str(work),extension=".npz",recursecheck=False,postprocess=postprocess)
    if exoplasim.Model.integritycheck(instance, str(archive)) != 1 or called != [str(staged)]:
        raise ValueError("Actual upstream NPZ fallback did not recover")
    if exoplasim.Model.integritycheck(instance, str(archive)) != 1 or len(called) != 1:
        raise ValueError("Existing NPZ incorrectly triggers fallback")
    with np.load(archive,allow_pickle=False) as data, np.load(work/"MOST.00000_metadata.npz",allow_pickle=False) as meta:
        arrays,lat,lon,gauss = unpack(data,meta)
    np.savez_compressed(work/"products.npz",latitude=lat,longitude=lon,gaussian_weights=gauss,**arrays)
    target.write_text(json.dumps({"variables":{k:v.reshape(2,-1).T.tolist() for k,v in arrays.items()},
        "interval_bounds_s":[0,432000,864000],"wrapper_NPZ":"PASS_PINNED_SUFFIX_AND_EXISTING_FILE",
        "bounds_origin_native_step":23040},allow_nan=False))
    staged.unlink()

if __name__ == "__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
