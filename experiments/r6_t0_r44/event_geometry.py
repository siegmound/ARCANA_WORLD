"""Actual SOURCE edge and material-owner geometry at the final R44 anchor."""
from pathlib import Path
import sys,json,time
import numpy as np
from run_r41 import read,write,MODES,YEAR,restore
from run_r44 import unpack
from restart_writer import RestartWriter
from endpoint_projection import ProjectedCentennial
from guard_audit import paths,CHECKPOINT
from physical_audit import interface_audit
from secular import vm
from global_initialization import RADIUS
from experiments.plate58_deforming_explore_v1.spherical_exterior import frames_and_cartesian

def main(root,audit,out,figure):
    r=read(root/"result.json");a=read(audit)
    assert r["status"]!="RUNNING"
    p40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    model=ProjectedCentennial(p40/"phase_reference",p40/"prestress_volume16")
    m=model.m;mesh=m.columns.mesh
    edges=np.asarray(mesh.boundary_edge_nodes)-1
    assert list(mesh.boundary_ids)==[x["boundary_id"] for x in a["edge_rows"]]
    incidence=np.array([x["face_ids"] for x in a["edge_rows"]])
    pairs=np.array([x["pair"] for x in a["edge_rows"]])
    crossed={x["boundary_id"] for x in r["events"]}
    xyz,radial,east,north=frames_and_cartesian(m.ll)
    mid=radial[edges].mean(axis=1);mid/=np.linalg.norm(mid,axis=1)[:,None]
    centres=radial[m.faces].mean(axis=1)
    normal=np.cross(mid,radial[edges[:,1]]-radial[edges[:,0]])
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    normal*=np.where(np.einsum("ij,ij->i",normal,centres[incidence[:,1]]-centres[incidence[:,0]])>0,1,-1)[:,None]
    def arc(x):
        return RADIUS*np.arctan2(np.linalg.norm(np.cross(x[edges[:,0]],x[edges[:,1]]),axis=1),np.sum(x[edges[:,0]]*x[edges[:,1]],axis=1))
    original_arc=arc(radial)
    writer=RestartWriter(root/"archive",readonly=True)
    records=[{"boundary_id":row["boundary_id"],"pair":row["pair"],"latent_E_m":max(0.,row["source_normal_m_per_year"])*r["clock_s"]/YEAR,"eligibility_crossed_lower_envelope":row["boundary_id"] in crossed,"physical_rift_state":None} for row in a["edge_rows"]]
    totals={};plot_geo=None
    for mode,factor in MODES.items():
        state=unpack(writer,r["final_checkpoint"],mode);parent=unpack(writer,CHECKPOINT,mode)
        interface=interface_audit(model,parent,state)
        u=state["u"].reshape(-1,2);v=state["v"].reshape(-1,2)
        U=u[:,0,None]*east+u[:,1,None]*north;V=v[:,0,None]*east+v[:,1,None]*north
        face_u=U[m.faces].mean(axis=1);face_v=V[m.faces].mean(axis=1)
        opening=np.einsum("ij,ij->i",face_u[incidence[:,1]]-face_u[incidence[:,0]],normal)
        rate=np.einsum("ij,ij->i",face_v[incidence[:,1]]-face_v[incidence[:,0]],normal)*YEAR
        stress_ratio=np.zeros(m.nt)
        for i,sample in enumerate(model.samples):
            C,cap,w,T,P,phase,V=model.coefficients(sample,state["geo"],state["heat"]/model.capacity,factor)
            valid=w>0;stress_ratio[valid]=np.maximum(stress_ratio[valid],vm(state["stress"][i][valid])/cap[valid])
        geom=np.asarray(state["geo"]["radial"],float);length=arc(geom);length_change=length-original_arc
        area=np.asarray(state["geo"]["face"],float)/np.asarray(parent["geo"]["face"],float)
        for i,row in enumerate(records):
            row[mode]={"edge_length_m":float(length[i]),"edge_length_change_from_SOURCE_m":float(length_change[i]),"centroid_normal_relative_displacement_m":float(opening[i]),"centroid_normal_relative_rate_m_per_year":float(rate[i]),"adjacent_area_ratio_from_R42":area[incidence[i]].tolist(),"adjacent_yield_ratio":stress_ratio[incidence[i]].tolist()}
        totals[mode]=interface
        if mode=="nominal":plot_geo=geom
    writer.close()
    report={"checkpoint":r["final_checkpoint"],"clock_s":r["clock_s"],"edge_count":len(edges),"mesh":mesh.normalized_sha256,"owners":12,"authority":"actual conditional continuum edge geometry; relative centroid motion is coarse resolved deformation, not fault slip","per_owner_material_stock_audit":totals,"edges":records}
    write(out,report)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection
    lon=np.degrees(np.arctan2(plot_geo[:,1],plot_geo[:,0]));lat=np.degrees(np.arcsin(np.clip(plot_geo[:,2],-1,1)))
    ll=np.column_stack((lon,lat));lines=ll[edges];valid=np.abs(lines[:,1,0]-lines[:,0,0])<180
    fig,ax=plt.subplots(figsize=(13,6),layout="constrained")
    ax.add_collection(LineCollection(lines[valid],colors="#547080",linewidths=.5))
    mask=np.array([row["boundary_id"] in crossed for row in records])
    centres=plot_geo[edges[mask]].mean(axis=1);centres/=np.linalg.norm(centres,axis=1)[:,None]
    ax.scatter(np.degrees(np.arctan2(centres[:,1],centres[:,0])),np.degrees(np.arcsin(centres[:,2])),s=12,color="#c4362c",label="Lower eligibility envelope crossed")
    ax.set(xlim=(-180,180),ylim=(-90,90),xlabel="Longitude",ylabel="Latitude",title=f"R44 SOURCE shared boundaries at {r['clock_s']/YEAR:,.6f} years")
    ax.legend(loc="lower left");fig.savefig(figure,dpi=160);plt.close(fig)

if __name__=="__main__":main(*map(Path,sys.argv[1:]))
