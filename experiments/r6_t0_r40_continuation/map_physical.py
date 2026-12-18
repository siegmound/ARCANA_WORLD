"""Derived physical fields on the global SOURCE sampling grid."""
from pathlib import Path
import sys
import json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm,TwoSlopeNorm
from campaign import restore
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from global_initialization import SOURCE,SECONDS_PER_YEAR
YEAR=SECONDS_PER_YEAR

def main(work,out):
    root=work/"physical_campaign"
    filename=root/"result.json" if (root/"result.json").exists() else root/"progress.json"
    r=json.loads(filename.read_text())
    first=r["checkpoints"][0]["payloads"]["nominal"]
    last=r["checkpoints"][-1]["payloads"]["nominal"]
    a=restore(root/"payloads"/first["file"],first["sha256"])
    b=restore(root/"payloads"/last["file"],last["sha256"])
    other=r["checkpoints"][-1]["payloads"]["lower_viscosity"]
    lower=restore(root/"payloads"/other["file"],other["sha256"])
    mesh=load_canonical_mesh(SOURCE);lat,lon=mesh.vertices_lat_lon.T
    z0,m0,b0=(a["geo"][k] for k in ("z","a","b"))
    z,m,base=(b["geo"][k] for k in ("z","a","b"))
    fields=[np.linalg.norm(b["u"].reshape(-1,2),axis=1),np.linalg.norm(b["v"].reshape(-1,2),axis=1)*YEAR,
        np.asarray((z-m)-(z0-m0),float),np.asarray((m-base)-(m0-b0),float),
        np.linalg.norm((lower["u"]-b["u"]).reshape(-1,2),axis=1)]
    fig,ax=plt.subplots(3,2,figsize=(13,10),layout="constrained")
    labels=["Cumulative material displacement (m)","Last-slab velocity (m/year)","Crust thickness change (m)",
        "Lithospheric mantle thickness change (m)","Lower-viscosity displacement difference (m)"]
    for i,(axis,field,label) in enumerate(zip(ax.flat,fields,labels)):
        if i in (0,1,4):
            high=max(float(np.max(field)),1e-10)
            bottom=max(float(np.percentile(field[field>0],2)) if np.any(field>0) else high/10,high*1e-6)
            values=np.maximum(field,bottom)
            scale=LogNorm(vmin=bottom,vmax=high)
            cmap="viridis"
        else:
            values=field;high=max(float(np.max(abs(field))),1e-10);scale=TwoSlopeNorm(vmin=-high,vcenter=0,vmax=high);cmap="RdBu_r"
        sc=axis.scatter(lon,lat,c=values,s=1.5,cmap=cmap,norm=scale,linewidths=0,rasterized=True)
        axis.set(xlim=(-180,180),ylim=(-90,90),xlabel="Longitude (°)",ylabel="Latitude (°)",title=label)
        axis.set_xticks(np.arange(-180,181,60));axis.set_yticks(np.arange(-90,91,30))
        fig.colorbar(sc,ax=axis,shrink=.82)
    ax.flat[-1].axis("off")
    fig.suptitle(f"ARCANA R40 — authorial global continuum at {b['clock']/YEAR:.4g} physical years",fontsize=15)
    fig.savefig(out/"global_physical_fields.png",dpi=180,metadata={"Software":"ARCANA R40"})
    plt.close(fig)
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
