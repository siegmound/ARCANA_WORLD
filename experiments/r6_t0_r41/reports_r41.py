"""Reproducible derived figures and measured conditional cost projections."""
from run_r41 import *
import statistics
def main(root,parent,out):
    r=read(root/"result.json")
    rows=r["accepted"]; years=r["clock_s"]/YEAR-10
    if not rows:return
    sizes=[sum(v["bytes"] for v in x["payloads"].values()) for x in rows]
    costs=[(x["trial_wall_s"]+x["checkpoint_wall_s"])/(x["dt_s"]/YEAR) for x in rows]
    rejected=sum(x["wall_s"] for x in r["rejected"])
    observed=(sum(x["trial_wall_s"]+x["checkpoint_wall_s"] for x in rows)+rejected)/years
    estimates=[]
    for target in (10000,100000,1000000):
        for label,rate,steps in (("fastest_observed",min(costs),1/max(x["dt_s"]/YEAR for x in rows)),("measured_mean",observed,len(rows)/years),("slowest_with_rejections",max(costs)*(1+max(len(r["rejected"])/len(rows),1)),max(len(rows)/years,1/min(x["dt_s"]/YEAR for x in rows)))):
            span=max(0,target-r["clock_s"]/YEAR);n=math.ceil(span*steps)
            estimates.append({"target_years":target,"scenario":label,"wall_seconds":span*rate,"wall_days":span*rate/86400,"accepted_anchors":n,"persistent_compressed_bytes":n*int(statistics.median(sizes)),"peak_measured_RSS_bytes":r["peak_RSS_bytes"]})
    write(out/"projections.json",{"qualified_clock_years":r["clock_s"]/YEAR,"observed_extension_years":years,"accepted":len(rows),"rejected":len(r["rejected"]),"wall_s_per_year":observed,"payload_median_bytes":int(statistics.median(sizes)),"payload_total_bytes":sum(sizes),"projection":estimates,"scope":"conditional computational estimates only; SOURCE event horizon 27123.405 years and rheology/contact changes constrain future physical admission"})
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import LogNorm,TwoSlopeNorm
    from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
    initial=read(root/"inherited.json")["checkpoints"][0]["payloads"]["nominal"]
    a=restore(parent/"physical_campaign/payloads"/initial["file"],initial["sha256"])
    refs=r["checkpoints"][-1]["payloads"]
    states={k:recover(root/"payloads"/v["file"],v) for k,v in refs.items()}
    b=states["nominal"];lat,lon=load_canonical_mesh(SOURCE).vertices_lat_lon.T
    z0,m0,b0=(a["geo"][k] for k in ("z","a","b"));z,m,base=(b["geo"][k] for k in ("z","a","b"))
    fields=[np.linalg.norm(b["u"].reshape(-1,2),axis=1),np.linalg.norm(b["v"].reshape(-1,2),axis=1)*YEAR,np.asarray((z-m)-(z0-m0),float),np.asarray((m-base)-(m0-b0),float)]+[np.linalg.norm((states[k]["u"]-b["u"]).reshape(-1,2),axis=1) for k in ("lower_viscosity","upper_viscosity")]
    names=["Cumulative displacement (m)","Velocity (m/year)","Crust thickness change (m)","Mantle thickness change (m)","Lower viscosity displacement difference (m)","Upper viscosity displacement difference (m)"]
    fig,ax=plt.subplots(3,2,figsize=(13,10),layout="constrained")
    for idx,(axis,field,label) in enumerate(zip(ax.flat,fields,names)):
        if idx in (2,3):
            high=max(float(np.max(abs(field))),1e-10);scale=TwoSlopeNorm(vmin=-high,vcenter=0,vmax=high);cmap="RdBu_r"
        else:
            high=max(float(np.max(field)),1e-10);bottom=max(high*1e-6,float(np.percentile(field[field>0],2)) if np.any(field>0) else high/10);bottom=min(bottom,high*.999);field=np.maximum(field,bottom);scale=LogNorm(vmin=bottom,vmax=high);cmap="viridis"
        sc=axis.scatter(lon,lat,c=field,s=1.5,cmap=cmap,norm=scale,linewidths=0,rasterized=True)
        axis.set(xlim=(-180,180),ylim=(-90,90),xlabel="Longitude (°)",ylabel="Latitude (°)",title=label)
        fig.colorbar(sc,ax=axis,shrink=.82)
    fig.suptitle(f"ARCANA R41 — global physical continuum at {b['clock']/YEAR:.6g} years")
    fig.savefig(out/"global_physical_fields.png",dpi=180,metadata={"Software":"ARCANA R41"});plt.close(fig)
    times=np.array([v["clock_s"]/YEAR for v in rows])
    fig,ax=plt.subplots(2,2,figsize=(11,8),layout="constrained")
    ax[0,0].plot(times,[v["dt_s"]/YEAR for v in rows]);ax[0,0].set_ylabel("Accepted slab (years)")
    for k in ("lower_viscosity","upper_viscosity"):
        ax[0,1].plot(times,[v["uncertainty"][k]["displacement_RMS_difference_m"] for v in rows],label=k)
    ax[0,1].legend();ax[0,1].set_ylabel("Displacement RMS difference (m)")
    ax[1,0].plot(times,np.cumsum(sizes)/1e9);ax[1,0].set_ylabel("Compressed checkpoint storage (GB)")
    ax[1,1].plot(times,[max(e["stress_increment_relative"] for e in v["local_error"].values()) for v in rows]);ax[1,1].axhline(ACCEPT["stress_increment"],color="r");ax[1,1].set_ylabel("Max stress refinement residual")
    for axis in ax.flat:axis.set_xlabel("Cumulative physical years")
    fig.savefig(out/"physical_evolution.png",dpi=180,metadata={"Software":"ARCANA R41"});plt.close(fig)
if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
