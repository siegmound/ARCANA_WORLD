"""Experimental continuous finite-width basal contact reference on SOURCE.

Weights describe a proposed mechanical reference field, never material
transfer or geological boundary classification. The full-width prior is
inherited from R6_BOUNDARY_ZONE_FOOTPRINT_AND_WIDTH_PRIOR_CONTRACT.
"""
from pathlib import Path
import json
import resource
import sys
import time

import numpy as np
from scipy.spatial import cKDTree
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from arcana_worldsim.r6.physical.boundary_geometry import SphericalSegment
from experiments.plate58_deforming_explore_v1.spherical_exterior import frames_and_cartesian
from global_initialization import SOURCE, RADIUS, SECONDS_PER_YEAR, bounds, read, sha


def main(output):
    start=time.monotonic()
    mesh=load_canonical_mesh(SOURCE)
    ll=mesh.vertices_lat_lon; xyz,radial,east,north=frames_and_cartesian(ll)
    faces=mesh.triangles-1
    edges=np.asarray(mesh.boundary_edge_nodes)-1
    boundary=read(SOURCE/'R6_T0_SHARED_BOUNDARY_STATE_MANIFEST.json')
    by_id={s['boundary_id']:s for s in boundary['segments']}
    pairs=np.array([by_id[key]['ordered_plate_pair'] for key in mesh.boundary_ids])
    membership=np.zeros((len(ll),12),dtype=bool)
    membership[faces.ravel(),np.repeat(mesh.triangle_plate_id,3)]=True
    assert np.all(membership.any(axis=1))
    a,b=radial[edges[:,0]],radial[edges[:,1]]
    midpoint=a+b;midpoint/=np.linalg.norm(midpoint,axis=1)[:,None]
    half_angles=np.arctan2(np.linalg.norm(np.cross(a,midpoint),axis=1),np.sum(a*midpoint,axis=1))
    # Bounding query includes every minor arc capable of reaching 500 km.
    max_angle=500000/RADIUS+float(half_angles.max())
    neighborhoods=cKDTree(midpoint).query_ball_point(radial,2*np.sin(max_angle/2)+1e-14)
    distance=np.full((len(ll),12),np.inf); distance[membership]=0.
    arc_normal=np.cross(a,b);arc_normal/=np.linalg.norm(arc_normal,axis=1)[:,None]
    checks=[]
    evaluated=0
    for i, ids in enumerate(neighborhoods):
        if not ids:
            continue
        j=np.asarray(ids,dtype=int); p=radial[i]; aa,bb,nn=a[j],b[j],arc_normal[j]
        dots=nn@p; projection=p-dots[:,None]*nn; projection/=np.linalg.norm(projection,axis=1)[:,None]
        inside=(np.einsum('ij,ij->i',np.cross(aa,projection),nn)>=-1e-13)&(np.einsum('ij,ij->i',np.cross(projection,bb),nn)>=-1e-13)
        endpoint=np.minimum(np.arctan2(np.linalg.norm(np.cross(aa,p),axis=1),aa@p),np.arctan2(np.linalg.norm(np.cross(bb,p),axis=1),bb@p))
        d=RADIUS*np.where(inside,np.arcsin(np.clip(abs(dots),0,1)),endpoint)
        np.minimum.at(distance[i],pairs[j].ravel(),np.repeat(d,2))
        evaluated+=len(j)
        if i%251==0:
            k=j[0]; l0,l1=ll[edges[k]]
            scalar=SphericalSegment(*l0,*l1).distance_m(*ll[i],RADIUS)
            checks.append(abs(float(d[0])-scalar))
    assert max(checks)<1e-5
    omega={p['plate_id']:p['euler_vector_rad_per_year'] for p in read(SOURCE/'R6_T0_CANONICAL_PLATE_KINEMATICS.json')['plates']}
    velocities=np.cross(np.asarray([omega[i] for i in range(12)])[None,:,:],xyz[:,None,:])/SECONDS_PER_YEAR
    records={}
    for width in (100000.,300000.,1000000.):
        x=np.clip(1-2*distance/width,0,1)
        weights=x*x*(3-2*x);weights/=weights.sum(axis=1)[:,None]
        count=np.count_nonzero(weights,axis=1)
        assert np.min(weights)>=0 and np.max(abs(weights.sum(axis=1)-1))<1e-14
        reference=np.einsum('ij,ijk->ik',weights,velocities)
        en=np.stack((np.sum(reference*east,axis=1),np.sum(reference*north,axis=1)),axis=1)
        boundary_nodes=np.unique(edges)
        core={str(i):int(np.count_nonzero((count==1)&(weights[:,i]==1))) for i in range(12)}
        records[str(int(width))]={'core_node_counts':core,'diffuse_nodes':int(np.count_nonzero(count>1)),
                                  'junction_overlap_nodes':int(np.count_nonzero(count>2)),
                                  'max_participating_plates':int(count.max()),'boundary_nodes_with_blended_reference':int(np.count_nonzero(count[boundary_nodes]>1)),
                                  'normalization_error':float(np.max(abs(weights.sum(axis=1)-1))),
                                  'reference_speed_m_per_year':bounds(np.linalg.norm(en,axis=1)*SECONDS_PER_YEAR)}
        np.savez_compressed(output/f'width_{int(width)}.npz',basal_reference_m_s=en,weights=weights)
    result={'scope':'AUTHORIAL_DIFFUSE_CONTACT_REFERENCE_GEOMETRY_SCREEN','source_boundary_sha256':sha(SOURCE/'R6_T0_SHARED_BOUNDARY_STATE_MANIFEST.json'),
            'distance_model':'great-circle SOURCE edges, matching the P1 carrier; finite corridor distance, not classified faults',
            'geometry_sha256':mesh.normalized_sha256,'nodes':len(ll),'edges':len(edges),'distance_evaluations':evaluated,
            'scalar_distance_checks':len(checks),'max_distance_error_m':max(checks),'width_cases':records,
            'qualified_contact_law':False,'qualified_physical_time_s':0,
            'wall_s':time.monotonic()-start,'peak_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (output/'contact.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]))
