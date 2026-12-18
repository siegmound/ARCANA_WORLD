"""Global R37 elastic alternative with explicit basal elastic support.

This screens the short-time rheological regime before any time integration.
The support is the instantaneous elastic analogue of the R35 Couette layer.
"""
from pathlib import Path
import json
import resource
import sys
import time

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from experiments.plate58_deforming_explore_v1.g3_gpe_hydrostatic import triangle_gpe_gradient_load
from experiments.plate58_deforming_explore_v1.spherical_exterior import frames_and_cartesian
from global_initialization import SOURCE, RADIUS, G, bounds, read, sha


def main(output, initial, spherical):
    start=time.monotonic()
    mesh=load_canonical_mesh(SOURCE);faces=mesh.triangles-1; ll=mesh.vertices_lat_lon
    xyz,radial,east,north=frames_and_cartesian(ll)
    with np.load(initial/'conditional_columns.npz') as data:
        areas=data['face_area_m2'];nodal_areas=data['nodal_area_m2']
    assert sha(spherical/'spherical_columns.npz')==read(spherical/'inventory.json')['state_sha256']
    with np.load(spherical/'spherical_columns.npz') as data:
        z,a,b=(data[k] for k in ('roof_radius_m','moho_radius_m','lab_radius_m'))
        c,m=z-a,a-b;rc=data['crust_density_kg_m3'];rm=data['mantle_density_kg_m3'];U=data['column_potential_energy_J_sr']/RADIUS**2
    t=time.monotonic()
    # R37 ak135 effective elastic analogue with PRE density. Integrate the
    # plane-stress Lame tensor over the two source layers in radial fractions.
    Gh=np.zeros(len(ll));Lh=np.zeros(len(ll))
    samples=[]
    for layer,thickness,density,top in ((1,c,rc,0.),(2,m,rm,c)):
        for frac in (np.arange(100)+.5)/100:
            depth=top+thickness*frac
            if layer==1:
                vp=np.where(depth<20000,5800.,6500.);vs=np.where(depth<20000,3460.,3850.)
            else:
                vp=np.where(depth<77500,8040.,8045.);vs=np.where(depth<77500,4480.,4490.)
            mu=density*vs**2;bulk=density*(vp**2-4*vs**2/3);lam=bulk-2*mu/3
            L=2*mu*lam/(lam+2*mu)
            Gh+=mu*thickness/100;Lh+=L*thickness/100
            samples.append((layer,frac))
    constitutive_s=time.monotonic()-t
    x=xyz[faces]; r=radial[faces];edge=x[:,1]-x[:,0];other=x[:,2]-x[:,0]
    cross=np.cross(edge,other);norm=np.linalg.norm(cross,axis=1);normal=cross/norm[:,None]
    normal*=np.where(np.einsum('ij,ij->i',normal,r.mean(axis=1))<0,-1.,1.)[:,None]
    e1=edge/np.linalg.norm(edge,axis=1)[:,None];e2=np.cross(normal,e1)
    off=x-x[:,0,None,:];X=np.einsum('tij,tj->ti',off,e1);Y=np.einsum('tij,tj->ti',off,e2)
    det=X[:,1]*Y[:,2]-X[:,2]*Y[:,1];gx=(np.roll(Y,-1,axis=1)-np.roll(Y,1,axis=1))/det[:,None];gy=(np.roll(X,1,axis=1)-np.roll(X,-1,axis=1))/det[:,None]
    B=np.zeros((len(faces),3,6))
    for j,direction in enumerate((east,north)):
        tx=np.einsum('tij,ti->tj',direction[faces],e1);ty=np.einsum('tij,ti->tj',direction[faces],e2)
        B[:,0,j::2]=gx*tx;B[:,1,j::2]=gy*ty;B[:,2,j::2]=gy*tx+gx*ty
    mu=Gh[faces].mean(axis=1);L=Lh[faces].mean(axis=1)
    D=np.zeros((len(faces),3,3));D[:,0,0]=D[:,1,1]=L+2*mu;D[:,0,1]=D[:,1,0]=L;D[:,2,2]=mu
    K=np.einsum('tki,tkl,tlj->tij',B,D,B)*norm[:,None,None]/2
    dof=(2*faces[:,:,None]+np.arange(2)).reshape(-1,6)
    A=sparse.coo_matrix((K.ravel(),(np.repeat(dof,6,axis=1).ravel(),np.tile(dof,(1,6)).ravel())),shape=(2*len(ll),)*2).tocsr()
    relative=U[faces]-U[faces[:,0],None]
    grad=(gx*relative).sum(axis=1)[:,None]*e1+(gy*relative).sum(axis=1)[:,None]*e2
    load=-norm[:,None]*grad/6
    local=np.stack([np.einsum('ti,tji->tj',load,basis[faces]) for basis in (east,north)],axis=2)
    for i in np.linspace(0,len(faces)-1,23,dtype=int):
        ref,_,_=triangle_gpe_gradient_load(ll[faces[i]],U[faces[i]])
        assert np.linalg.norm(local[i]-ref)/max(np.linalg.norm(ref),1.)<1e-10
    f=np.bincount(dof.ravel(),local.ravel(),minlength=2*len(ll))
    # Fixed deep mantle reference supplies elastic shear traction per area.
    # It's a T0 diagnostic and has no long-duration calibration.
    foundation=np.repeat(nodal_areas*rm*4480.**2/70000.,2)
    H=A+sparse.diags(foundation)
    assembly_s=time.monotonic()-t-constitutive_s
    t=time.monotonic();u=spsolve(H,f);solve_s=time.monotonic()-t
    relative_res=float(np.linalg.norm(H@u-f)/np.linalg.norm(f))
    work=float(u@f); twice_energy=float(u@(A@u)+np.sum(foundation*u*u))
    work_rel=abs(work-twice_energy)/max(work,twice_energy)
    assert max(relative_res,work_rel)<1e-10
    strain=np.einsum('tij,tj->ti',B,u[dof]);xx,yy,xy=strain.T
    # Same R35 Coulomb differential-strength hypothesis, tested across all
    # radial samples with pressure, layer density and actual strain.
    fc=c[faces].mean(axis=1);fm=m[faces].mean(axis=1);frc=rc[faces].mean(axis=1);frm=rm[faces].mean(axis=1)
    max_ratio=0.;yield_count=0;worst_layer=0;worst_face=0
    for layer,frac in samples:
        if layer==1:
            depth=fc*frac;rho=frc;vp=np.where(depth<20000,5800.,6500.);vs=np.where(depth<20000,3460.,3850.)
        else:
            depth=fc+fm*frac;rho=frm;vp=np.where(depth<77500,8040.,8045.);vs=np.where(depth<77500,4480.,4490.)
        mu=rho*vs**2;bulk=rho*(vp**2-4*vs**2/3);lam=bulk-2*mu/3;L=2*mu*lam/(lam+2*mu)
        sx=(2*mu+L)*xx+L*yy;sy=(2*mu+L)*yy+L*xx;shear=mu*xy
        equivalent=np.sqrt(sx*sx+sy*sy-sx*sy+3*shear*shear)
        pressure=G*(frc*np.minimum(depth,fc)+rho*np.maximum(depth-fc,0))
        pore=G*1000*depth if layer==1 else 0.
        cap=2*(pressure-pore)*.6/(np.sqrt(1+.6**2)-.6)
        ratio=equivalent/cap
        yield_count+=int(np.count_nonzero(ratio>1))
        if float(ratio.max())>max_ratio:
            max_ratio=float(ratio.max());worst_layer=layer;worst_face=int(ratio.argmax())+1
    np.savez_compressed(output/'prestress.npz',displacement_m=u.reshape(-1,2),engineering_strain=strain)
    result={'scope':'CONDITIONAL_GLOBAL_R37_ELASTIC_PRESTRESS_SCREEN','geometry_sha256':mesh.normalized_sha256,
            'basal_model':'instantaneous linear elastic shear layer, 70 km depth, PRE density and R37 mantle shear speed',
            'mechanical_residual':relative_res,'work_relative':work_rel,'stored_elastic_energy_J':twice_energy/2,
            'displacement_m':bounds(np.linalg.norm(u.reshape(-1,2),axis=1)),'strain_absolute_max':float(np.max(abs(strain))),
            'sample_count':len(samples)*len(faces),'samples_exceeding_coulomb_cap':yield_count,
            'max_stress_over_coulomb':max_ratio,'worst_layer':worst_layer,'worst_SOURCE_triangle':worst_face,
            'coulomb_gate_pass':yield_count==0,'constitutive_s':constitutive_s,'assembly_s':assembly_s,'solve_s':solve_s,
            'wall_s':time.monotonic()-start,'peak_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            'physical_time_s':0,'long_duration_qualified':False}
    (output/'elastic.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
