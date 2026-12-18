"""Independent readback of planar parent force and torque from observed increments."""
from pathlib import Path
import sys
import numpy as np
from initialize import read,write,pre_for_nodes,frames_and_cartesian,tangent_log_map,triangle_B,column_hydrostatics,G,RADIUS,YEAR


def audit(work):
    p=read(work/"contract.json")
    ids=p["nodes"]
    index={n:i for i,n in enumerate(ids)}
    pre=pre_for_nodes(set(ids))
    ll=np.array(p["canonical_lat_lon"])
    xy=tangent_log_map(ll,ll.mean(axis=0))
    xyz,_,_,_=frames_and_cartesian(ll,RADIUS)
    _,_,e,n=frames_and_cartesian([ll.mean(axis=0)],RADIUS)
    rigid=(np.cross(p["euler_rad_per_year"],xyz)/YEAR)@np.vstack((e,n)).T
    out={}
    for name,feg,flow in p["cases"]:
        r=read(work/"mechanical.json")[name]
        q=np.array(r["all_velocity_increment_m_s"])
        reaction=np.array(r["outer_reaction_N"])
        h=p["feg_elevation_m" if feg else "isostatic_elevation_m"]
        col=[column_hydrostatics(pre[node],height,gravity_m_s2=G,reference_elevation_m=-200000.) for node,height in zip(ids,h)]
        potential=np.array([v["gpe_J_m2"] for v in col])
        area_weight=np.zeros(len(ids))
        gpe=np.zeros_like(q)
        for nodes in p["triangles"].values():
            ix=[index[node] for node in nodes]
            B,area=triangle_B(xy[ix])
            gradient=np.array([B[0,::2]@potential[ix],B[1,1::2]@potential[ix]])
            gpe[ix]-=area*gradient/3
            area_weight[ix]+=area/3
        basal=area_weight[:,None]*(1e19/70000)*((flow-1)*rigid-q)
        loads=[gpe,basal,reaction]
        total=sum(loads)
        moment=lambda f:float(np.sum(xy[:,0]*f[:,1]-xy[:,1]*f[:,0]))
        force_scale=max(sum(np.linalg.norm(f,axis=1).sum() for f in loads),1.)
        torque_scale=force_scale*np.max(np.linalg.norm(xy,axis=1))
        force_error=float(np.linalg.norm(total.sum(axis=0))/force_scale)
        torque_error=abs(moment(total))/torque_scale
        assert force_error<1e-10 and torque_error<1e-10
        out[name]={"GPE_force_N":gpe.sum(axis=0).tolist(),"basal_force_N":basal.sum(axis=0).tolist(),
                   "cut_force_N":reaction.sum(axis=0).tolist(),"torques_N_m":[moment(f) for f in loads],
                   "force_relative":force_error,"torque_relative":torque_error,
                   "reference_column_mass_kg":float(sum(area_weight*np.array([x["hydrostatic_normal_pressure_Pa"] for x in col])/G))}
    return out


if __name__=="__main__":
    write(Path(sys.argv[2]),audit(Path(sys.argv[1])))
