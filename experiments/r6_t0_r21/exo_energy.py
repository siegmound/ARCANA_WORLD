"""Resolve atmosphere energy components on the retained native R21 snapshots."""
import json
from pathlib import Path
import sys
import numpy as np

def main(snapshot, output):
    from exoplasim import pyburn
    data = pyburn.dataset(str(snapshot),["130","131","132","133","134","156"],
                          radius=1.,gravity=9.80665,gascon=287.0479882271194)
    if not {"ta","ua","va","hus","ps","zg","lat","lon","lev","time"} <= set(data):
        raise ValueError(f"Missing native reconstruction inputs: {set(data)}")
    p, hum, t, u, v, z, lat, sigma = (data[key][0] for key in ("ps","hus","ta","ua","va","zg","lat","lev"))
    if any(array.shape!=(2,10,32,64) for array in (hum,t,u,v)) or z.shape!=(2,11,32,64) or p.shape!=(2,32,64):
        raise ValueError("Unexpected energy support")
    if any(not np.isfinite(array).all() for array in (p,hum,t,u,v,z)):
        raise ValueError("Bad energy fields")
    edges = [0.]
    for layer in sigma:
        edges.append(2*layer-edges[-1])
    dsigma = np.diff(edges)
    if not (np.all(dsigma>0) and abs(edges[-1]-1)<1e-6):
        raise ValueError("Sigma support")
    order=np.argsort(lat)
    nodes, gauss=np.polynomial.legendre.leggauss(32)
    if not np.allclose(np.sin(np.deg2rad(lat[order])),nodes,atol=1e-6,rtol=0.):
        raise ValueError("Gaussian support")
    # Dry and vapour sensible internal energy using native thermodynamic constants.
    cv = (287.0479882271194/0.286-287.0479882271194)*(1-hum)+(1870.-461.5)*hum
    dm = 100*p[:,None,:,:]/9.80665*dsigma[None,:,None,None]
    def global_energy(specific):
        return ((specific*dm).sum(axis=1)[:,order,:].mean(axis=-1) @ (gauss/2.)).tolist()
    report={"steps_zero_based":data["time"][0].tolist(),"sample_duration_boundaries":None,
          "air_internal_sensible_J_m2":global_energy(cv*t),
          "geopotential_J_m2":global_energy(9.80665*.5*(z[:,:-1]+z[:,1:])),
          "kinetic_J_m2":global_energy(.5*(u*u+v*v)),
          "vapor_latent_reference_J_m2":global_energy(2.5e6*hum),
          "authority":"Native model state as interpreted by pinned Pyburn at snapshot times, not restart endpoints.",
          "limitations":"Hydrostatic Pyburn geopotential at interface-averaged layers and ideal-gas sensible-energy diagnostic; condensed phase and precise numerical exchanges remain unbound."}
    with output.open("x") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)

if __name__ == "__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
