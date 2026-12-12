"""Conservative SOURCE triangle intersections on a declared Gaussian support."""
from math import pi
from pathlib import Path
import sys

import numpy as np
from scipy import sparse

from identity import CODE, FAIR, REPO, read, sha, write

N_LAT,N_LON=32,64
DLON=2*pi/N_LON


def sources():
    base=REPO.parent
    geo=next((base/"ARCANA_R6_T0_R11_DELIVERY_NEW01/extracted").iterdir())
    thermal=base/"ARCANA_WORLD_EVIDENCE/R6/R6_G43_T0_MANTLE_HANDOFF_NEW01"
    authority=read(geo/"geography/geography.json")
    ledger=geo/"geography/triangle_ledger.npz"
    mesh=thermal/"T0_THERMAL_SOURCE_PACKET.npz"
    assert sha(ledger)==authority["provenance"]["triangle_ledger"]==read(geo/"MANIFEST.json")["files"]["geography/triangle_ledger.npz"]
    assert sha(ledger)==read(FAIR/"climate.json")["SOURCE_ownership"]["triangle_ledger_sha256"]
    assert sha(thermal/"MANIFEST.json")==read(CODE.parent/"r6_t0_r9/pin.json")["G43_manifest"]
    assert sha(mesh)==authority["provenance"]["G43"]
    assert sha(mesh)==read(thermal/"MANIFEST.json")["files"][mesh.name]
    return np.load(mesh),np.load(ledger),authority


def clip(poly,axis,coord,sign):
    out=[]
    prev=poly[-1]
    d=(prev[axis]-coord)*sign
    for point in poly:
        e=(point[axis]-coord)*sign
        if (d>=0)!=(e>=0):
            out.append((d*point-e*prev)/(d-e))
        if e>=0:
            out.append(point)
        prev,d=point,e
    return out


def area(poly):
    xy=np.asarray(poly)
    xy=xy-xy[0]
    return abs(float(xy[:,0]@np.roll(xy[:,1],-1)-xy[:,1]@np.roll(xy[:,0],-1)))/2


def spherical_clip(poly,normal):
    out=[]
    prev=poly[-1]
    d=float(prev@normal)
    for point in poly:
        e=float(point@normal)
        if (d>=0)!=(e>=0):
            x=(abs(d)*point+abs(e)*prev)
            out.append(x/np.linalg.norm(x))
        if e>=0:
            out.append(point)
        prev,d=point,e
    return out


def spherical_area(poly):
    a=poly[0]
    return sum(2*np.arctan2(abs(a@np.cross(b,c)),1+a@b+b@c+c@a)
               for b,c in zip(poly[1:-1],poly[2:],strict=True))


def polar_intersections(vertices,band):
    parts=[]
    for i in range(N_LON):
        west,east=(i-.5)*DLON,(i+.5)*DLON
        poly=spherical_clip(vertices,np.array((-np.sin(west),np.cos(west),0.)))
        if len(poly)<3:
            continue
        poly=spherical_clip(poly,np.array((np.sin(east),-np.cos(east),0.)))
        if len(poly)>=3:
            sr=spherical_area(poly)
            if sr>1e-20:
                parts.append((N_LON*band+i,sr))
    return parts


def intersections(vertices,angles,z_edges,segments):
    centroid=vertices.sum(axis=1)
    center=np.arctan2(centroid[:,1],centroid[:,0])
    def unwrap(x,c):
        return c+((x-c+pi)%(2*pi)-pi)
    def bins(lon,z):
        return np.floor((lon+DLON/2)/DLON).astype(int),np.clip(np.searchsorted(z_edges,z,side="right")-1,0,N_LAT-1)
    a=vertices
    b=np.roll(a,-1,axis=1)
    mid=a+b
    mid/=np.linalg.norm(mid,axis=2,keepdims=True)
    cloud=np.concatenate((a,mid),axis=1)
    points=unwrap(np.arctan2(cloud[:,:,1],cloud[:,:,0]),center[:,None])
    ilon,ilat=bins(points,cloud[:,:,2])
    single=(ilon.min(axis=1)==ilon.max(axis=1))&(ilat.min(axis=1)==ilat.max(axis=1))
    # Great-circle extremum is bounded by the largest angular edge squared / 8.
    bound=np.max(np.sum((a-b)**2,axis=2),axis=1)*0.13
    single&=(cloud[:,:,2].min(axis=1)-bound>=z_edges[ilat[:,0]])
    single&=(cloud[:,:,2].max(axis=1)+bound<=z_edges[ilat[:,0]+1])
    rows=list((N_LON*ilat[:,0]+ilon[:,0]%N_LON)[single])
    cols=list(np.flatnonzero(single))
    data=list(angles[single])
    max_norm_change=0.
    ts=np.linspace(0,1,segments+1)
    for k in np.flatnonzero(~single):
        polar=0 if vertices[k,:,2].max()<=z_edges[1] else N_LAT-1 if vertices[k,:,2].min()>=z_edges[-2] else None
        if polar is not None:
            parts=polar_intersections(vertices[k],polar)
        else:
            v=[]
            for i,j in ((0,1),(1,2),(2,0)):
                aa,bb=vertices[k,[i,j]]
                path=(1-ts[:,None])*aa+ts[:,None]*bb
                path/=np.linalg.norm(path,axis=1,keepdims=True)
                lon=unwrap(np.arctan2(path[:,1],path[:,0]),center[k])
                if abs(aa[2])>1-1e-14:
                    lon[0]=lon[1]
                if abs(bb[2])>1-1e-14:
                    lon[-1]=lon[-2]
                v.extend(np.column_stack((lon,path[:,2])))
            v=np.asarray(v)
            ii,jj=bins(v[:,0],v[:,1])
            parts=[]
            for iy in range(jj.min(),jj.max()+1):
                box=clip(v,1,z_edges[iy],1)
                if len(box)<3:
                    continue
                box=clip(box,1,z_edges[iy+1],-1)
                if len(box)<3:
                    continue
                for ix in range(ii.min(),ii.max()+1):
                    poly=clip(box,0,(ix-.5)*DLON,1)
                    if len(poly)<3:
                        continue
                    poly=clip(poly,0,(ix+.5)*DLON,-1)
                    if len(poly)>=3:
                        sr=area(poly)
                        if sr>0:
                            parts.append((N_LON*iy+ix%N_LON,sr))
        total=sum(sr for _,sr in parts)
        assert total>0 and abs(total/angles[k]-1)<.01,(k, total,angles[k])
        max_norm_change=max(max_norm_change,abs(total/angles[k]-1))
        for index,sr in parts:
            rows.append(index)
            cols.append(k)
            data.append(sr/total*angles[k])
    matrix=sparse.coo_matrix((data,(rows,cols)),shape=(N_LAT*N_LON,len(angles))).tocsr()
    return matrix,float(max_norm_change)


def main(work):
    mesh,data,authority=sources()
    ids=data["triangle_node_id"]
    assert np.array_equal(ids,mesh["triangle_node_id"])
    pos=np.searchsorted(mesh["node_id"],ids)
    assert np.array_equal(mesh["node_id"][pos],ids)
    vertices=mesh["unit_xyz"][pos]
    angles=data["solid_angle_sr"]
    land,wet=data["land"],data["ocean_elevation_known"]
    assert (land^wet).all() and np.isclose(angles.sum(),4*pi,rtol=0,atol=1e-12)
    z,w=np.polynomial.legendre.leggauss(N_LAT)
    edges=np.r_[-1,-1+np.cumsum(w)]
    edges[-1]=1.
    coarse,_=intersections(vertices,angles,edges,64)
    matrix,renorm=intersections(vertices,angles,edges,128)
    cell_angle=np.repeat(w*DLON,N_LON)
    observed=np.asarray(matrix.sum(axis=1)).ravel()
    owner_areas=np.column_stack((matrix@land.astype(float),matrix@wet.astype(float)))
    assert np.max(abs(np.asarray(matrix.sum(axis=0)).ravel()-angles))<1e-16
    delta=np.asarray(abs(matrix-coarse).sum(axis=1)).ravel()/cell_angle
    err=abs(observed-cell_angle)/cell_angle
    convergence_limit=1e-5
    admissible=max(err)<=convergence_limit and max(delta)<=convergence_limit
    zsea=authority["shoreline_interval_m"]
    elev=data["rock_top_elevation_m"]
    land_elev=np.divide(matrix@np.where(land,elev,0),owner_areas[:,0],
                        out=np.full(len(observed),np.nan),where=owner_areas[:,0]>0)
    wet_depth=np.stack([np.divide(matrix@np.where(wet,sea-elev,0),owner_areas[:,1],
                                  out=np.full(len(observed),np.nan),where=owner_areas[:,1]>0) for sea in zsea])
    np.savez_compressed(work/"source_mapping.npz",weights=matrix.data,triangles=matrix.indices,pointers=matrix.indptr,
                        cell_angle=cell_angle,source_angle=angles,land_wet_angle=owner_areas,
                        land_elevation_m=land_elev,bathymetry_endmembers_m=wet_depth,sin_lat_edges=edges,
                        native_ids=np.array([f"T21-L10-gp-{N_LAT-1-j:02d}-{i:02d}" for j in range(N_LAT) for i in range(N_LON)]))
    inherited=read(FAIR/"climate.json")
    return {"verdict":"BLOCKED_STELLAR_SPECTRUM_PHASE_AND_VERTICAL_INITIAL_SUPPORT",
            "SOURCE_epoch":"T0_210_Ma_before_reference","stellar_evolutionary_age":None,
            "SOURCE_commit":authority["provenance"]["SOURCE"],"G43_mesh_sha256":authority["provenance"]["G43"],
            "triangle_ledger_sha256":authority["provenance"]["triangle_ledger"],
            "radius_m":authority["radius_m"],"g_m_s2":authority["gravity_m_s2"],
            "horizontal":{"verdict":"PASS_STATIC_CONSERVATIVE_INTERSECTION" if admissible else "PARTIAL_TARGET_AREA_CONVERGENCE",
                "grid":"Declared ExoPlaSim T21 Gaussian support, cell footprints use Gaussian quadrature mass in sine latitude.",
                "connections":int(matrix.nnz),"SOURCE_triangles":len(angles),"target_cells":len(cell_angle),
                "triangle_owned_solid_angle_sr":owner_areas.sum(axis=0).tolist(),
                "max_target_area_relative_defect":float(max(err)),
                "absolute_target_area_defect_sr":float(np.abs(observed-cell_angle).sum()),
                "128_vs_64_subedge_max_row_relative_L1":float(max(delta)),
                "max_pre_normalization_source_row_relative_defect":renorm,
                "spherical_arc_convergence_gate":convergence_limit,
                "mixed_cells":int(np.sum((owner_areas>0).all(axis=1))),
                "area_support_uncertainty":"Clip densely sampled great-circle edges in equal-area coordinates; show convergence and independent target margins.",
                "extensive_semantics":"Source totals apportioned by intersection/source area. All source rows close exactly.",
                "intensive_semantics":"Owner-specific area weight with unsupported fields carried as NaN in NPZ.",
                "uncovered_or_overcovered_target_area_sr":float(np.abs(observed-cell_angle).sum()),
                "independently_mapped_elevation_and_bathymetry":True,"mapping_sha256":sha(work/"source_mapping.npz")},
            "conditional_scenario_design":inherited["review_options"],"conditional_support":inherited["conditional_candidate_support"],
            "witness_counts":inherited["review_witnesses"],"geographic_diagnostics_run":0,
            "missing_inputs":["Dated stellar spectrum and allowed radiative bands", "Selected noncanonical forcing witnesses",
                "Dated seasonal phase and governed orbital/rotation alternatives",
                "Native vertical height/pressure join and geographically owned dry/vapor and cap inventory"],
            "frozen_diagnostics":{"families":2,"maximum_model_years_per_family":1,"comparison":"Uninterrupted, owned geometry and dated forcing, initial sensitivity documented.",
                "seasonal_ice_support":"Local GSW freezing, buoyancy/displacement/brine or bed/loading/runoff gates; long-term persistence needs separate evidence."},
            "cryosphere":inherited["cryosphere"],"canonical":False}


if __name__=="__main__":
    work=Path(sys.argv[1])
    write(work/"climate.json",main(work))
