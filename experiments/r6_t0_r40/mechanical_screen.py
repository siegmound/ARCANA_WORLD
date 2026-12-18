"""Global reduced membrane equilibrium using R35 dimensional hypotheses.

This is a physical load/constitutive screening calculation. R35 secant
regularization and the oceanic diabase comparator are explicitly conditional.
"""
from pathlib import Path
import json
import resource
import sys
import time

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve, splu
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from experiments.plate58_deforming_explore_v1.g3_gpe_hydrostatic import triangle_gpe_gradient_load
from experiments.plate58_deforming_explore_v1.exterior_variational import integrated_viscosity_tensor
from experiments.plate58_deforming_explore_v1.spherical_exterior import frames_and_cartesian, spherical_triangle_geometry
from global_initialization import SOURCE, PRE, G, RADIUS, bounds, read, sha, SECONDS_PER_YEAR
import scaling

RATE = 1e-15
GAS = 8.314462618


def column_properties(pre, reference_rate, regularize=True):
    n = len(pre['node_id'])
    c = pre['crust_thickness_m']
    m = pre['mantle_lithosphere_thickness_m']
    rc, rm = pre['crust_density_kg_m3'], pre['mantle_density_kg_m3']
    ocean = pre['crust_material_code'] == 2
    integrated = np.zeros(n)
    clipped = 0
    maximum_pressure = 0.
    for layer, thickness, top, density in ((1,c,0.,rc),(2,m,c,rm)):
        prefix = f'layer{layer}'
        for frac in (np.arange(100)+.5)/100:
            local = thickness*frac
            depth = top + local
            pressure = G*(rc*np.minimum(depth,c)+density*np.maximum(depth-c,0))
            maximum_pressure = max(maximum_pressure, float(pressure.max()))
            t = ((pre[prefix+'_c3_k_m3']*local+pre[prefix+'_c2_k_m2'])*local+pre[prefix+'_c1_k_m'])*local+pre[prefix+'_c0_k']
            pore = G*1000*depth if layer==1 else 0.
            failure = 2*np.maximum(pressure-pore,0)*.6/(np.sqrt(1+.6**2)-.6)
            if layer==1:
                f = np.maximum(.5*pore,1e6)/1e6
                weight = np.clip((pressure-560e6)/140e6,0,1)
                loglow = np.log(1e6)+(np.log(reference_rate)+9.3*np.log(10)-.49*np.log(f)+(118000+pressure*2.59e-6)/(GAS*t))/3.5
                loghigh = np.log(1e6)+(np.log(reference_rate)+7.9*np.log(10)-.49*np.log(f)+(77000+pressure*2.59e-6)/(GAS*t))/2
                # Independent dry diabase R34 comparator: Columbia lower A.
                logdiabase = np.log(1e6)+(np.log(reference_rate/80)+485000/(GAS*t))/4.7
                logcreep = np.where(ocean,logdiabase,(1-weight)*loglow+weight*loghigh)
            else:
                logcreep = (np.log(reference_rate/1.1e-16)+(530000+pressure*14e-6)/(GAS*t))/3.5
            stress = np.exp(np.minimum(logcreep,np.log(failure)))
            raw = stress/(3*reference_rate)
            eta = np.clip(raw,1e19,1e25) if regularize else raw
            clipped += np.count_nonzero(eta!=raw)
            integrated += eta*thickness/100
    return integrated, {'sample_count':200*n,'regularized_samples':int(clipped),'max_sample_P_Pa':maximum_pressure}


def main(output, initial, iterations=1, regularize=True, spherical=None, contact=None, equilibrate=True):
    begin = time.monotonic()
    mesh = load_canonical_mesh(SOURCE)
    ll,faces = mesh.vertices_lat_lon,mesh.triangles-1
    xyz,radial,east,north = frames_and_cartesian(ll)
    names = read(SOURCE/(PRE+'.json'))['field_order']
    pre = dict(zip(names,np.loadtxt(SOURCE/(PRE+'.dat'),skiprows=1).T,strict=True))
    assert sha(initial/'conditional_columns.npz') == read(initial/'initialization.json')['state_file_sha256']
    with np.load(initial/'conditional_columns.npz') as data:
        area = data['face_area_m2']; nodal_area = data['nodal_area_m2']; U = data['-250000_nominal_stock_conserving_gpe_J_m2']
    if spherical is not None:
        report=read(spherical/'inventory.json')
        path=spherical/'spherical_columns.npz'
        assert sha(path)==report['state_sha256']
        with np.load(path) as data:
            roof,moho,lab=(data[key] for key in ('roof_radius_m','moho_radius_m','lab_radius_m'))
            c,m=roof-moho,moho-lab
            # Material-coordinate temperature reconstruction preserves the
            # original PRE temperature of each radial fraction at T0.
            for layer,old,new in ((1,pre['crust_thickness_m'],c),(2,pre['mantle_lithosphere_thickness_m'],m)):
                for order in (1,2,3):
                    key=f'layer{layer}_c{order}_k_m'+(str(order) if order>1 else '')
                    pre[key]=pre[key]*(old/new)**order
            pre['crust_thickness_m']=c
            pre['mantle_lithosphere_thickness_m']=m
            U=data['column_potential_energy_J_sr']/RADIUS**2
    t = time.monotonic()
    eta, sample = column_properties(pre,RATE,regularize)
    constitutive_s = time.monotonic()-t
    # R35 lambda_h = 2 eta_h, R39 dimensionless element batch reused.
    scaling.D = integrated_viscosity_tensor(1.,2.)
    t = time.monotonic()
    K, _, _ = scaling.element_batch(ll,faces)
    dof = (2*faces[:,:,None]+np.arange(2)).reshape(-1,6)
    row_index=np.repeat(dof,6,axis=1).ravel(); col_index=np.tile(dof,(1,6)).ravel()
    def tangent(viscosity):
        return sparse.coo_matrix(((K*viscosity[faces].mean(axis=1)[:,None,None]).ravel(),(row_index,col_index)),shape=(2*len(ll),)*2).tocsr()
    # Vectorized R34 facet GPE load; independent scalar checks below.
    x=xyz[faces]; r=radial[faces]; a=x[:,1]-x[:,0]; b=x[:,2]-x[:,0]
    cross=np.cross(a,b); norm=np.linalg.norm(cross,axis=1); normal=cross/norm[:,None]
    normal*=np.where(np.einsum('ij,ij->i',normal,r.mean(axis=1))<0,-1.,1.)[:,None]
    e1=a/np.linalg.norm(a,axis=1)[:,None]; e2=np.cross(normal,e1)
    off=x-x[:,0,None,:]; X=np.einsum('tij,tj->ti',off,e1); Y=np.einsum('tij,tj->ti',off,e2)
    det=X[:,1]*Y[:,2]-X[:,2]*Y[:,1]
    gx=(np.roll(Y,-1,axis=1)-np.roll(Y,1,axis=1))/det[:,None]
    gy=(np.roll(X,1,axis=1)-np.roll(X,-1,axis=1))/det[:,None]
    rel=U[faces]-U[faces[:,0],None]
    grad=(gx*rel).sum(axis=1)[:,None]*e1+(gy*rel).sum(axis=1)[:,None]*e2
    load=-norm[:,None]*grad/6
    local=np.stack([np.einsum('ti,tji->tj',load,basis[faces]) for basis in (east,north)],axis=2)
    for i in np.linspace(0,len(faces)-1,23,dtype=int):
        check,_,_=triangle_gpe_gradient_load(ll[faces[i]],U[faces[i]])
        assert np.linalg.norm(local[i]-check)/max(np.linalg.norm(check),1.)<1e-10
    f=np.bincount(dof.ravel(),local.ravel(),minlength=2*len(ll))
    assembly_s=time.monotonic()-t
    omega={p['plate_id']:p['euler_vector_rad_per_year'] for p in read(SOURCE/'R6_T0_CANONICAL_PLATE_KINEMATICS.json')['plates']}
    absolute=np.cross(np.array([omega[int(p)] for p in mesh.triangle_plate_id])[:,None,:],x)/SECONDS_PER_YEAR
    # A finite continuous field cannot exactly carry distinct boundary Euler
    # traces. This candidate uses areally averaged basal reference velocities
    # as a diffuse-layer comparison, and measures their mismatch.
    face_target=np.stack([np.einsum('tji,tji->tj',absolute,basis[faces]) for basis in (east,north)],axis=2)
    target=np.bincount(dof.ravel(),(face_target*area[:,None,None]/3).ravel(),minlength=2*len(ll))/np.repeat(nodal_area,2)
    drag=np.repeat(nodal_area,2)*1e19/70000.
    records={}
    cases=[('stationary_mantle',np.zeros_like(target)),('Euler_following_basal_reference',target)]
    if contact is not None:
        with np.load(contact) as data:
            diffuse=data['basal_reference_m_s'].ravel()
        cases=[('stationary_mantle',np.zeros_like(target)),('diffuse_Euler_basal_reference',diffuse)]
    for name,base in cases:
        current=eta.copy()
        iteration_log=[]
        for iteration in range(iterations):
            A=tangent(current)
            H=A+sparse.diags(drag);rhs=f+drag*base
            t=time.monotonic()
            if regularize or not equilibrate:
                velocity=spsolve(H,rhs)
            else:
                # Preserve the physical equation while equilibrating the
                # diagonal and reusing a factored operator for residual fixes.
                scale=1/np.sqrt(H.diagonal())
                diagonal=sparse.diags(scale)
                factor=splu((diagonal@H@diagonal).tocsc())
                velocity=scale*factor.solve(scale*rhs)
                for _ in range(5):
                    defect=rhs-H@velocity
                    if np.linalg.norm(defect)/np.linalg.norm(rhs)<1e-10:
                        break
                    velocity+=scale*factor.solve(scale*defect)
            solve_s=time.monotonic()-t
            residual=H@velocity-rhs; relative=float(np.linalg.norm(residual)/np.linalg.norm(rhs))
            membrane=float(velocity@(A@velocity)); basal=float(np.sum(drag*(velocity-base)**2))
            external=float(velocity@f+np.sum(drag*base*(base-velocity)))
            work=abs(external-membrane-basal)/max(abs(external),membrane+basal)
            if max(relative,work)>=1e-10:
                failure={'case':name,'iteration':iteration+1,'relative_residual':relative,'work_relative':work,
                         'diagonal_condition_proxy':float(H.diagonal().max()/H.diagonal().min()),'viscosity_bounds':bounds(current),
                         'status':'REJECT_MECHANICAL_BALANCE'}
                (output/(name+'_failure.json')).write_text(json.dumps(failure,indent=2,allow_nan=False)+'\n')
                break
            v=velocity.reshape(-1,2)
            vx=east*v[:,0,None]+north*v[:,1,None]; fv=vx[faces]
            v1=np.einsum('tji,ti->tj',fv,e1); v2=np.einsum('tji,ti->tj',fv,e2)
            xx=(gx*v1).sum(axis=1);yy=(gy*v2).sum(axis=1);xy=(gy*v1+gx*v2).sum(axis=1)
            rate=np.sqrt(2/3*(xx**2+yy**2+(xx+yy)**2+xy**2/2))
            # Re-evaluate R35/diabase secant operator at actual element rates.
            # Interpolate nodal rates as an areal projection for constitutive audit.
            nodal_rate=np.bincount(faces.ravel(),np.repeat(area*rate/3,3),minlength=len(ll))/nodal_area
            updated,local_samples=column_properties(pre,np.maximum(nodal_rate,1e-100),regularize)
            ratio=current/updated
            mismatch=np.linalg.norm(fv-absolute,axis=2)*SECONDS_PER_YEAR
            defect=float(np.max(abs(ratio-1)))
            iteration_log.append({'iteration':iteration+1,'secant_defect':defect,'relative_residual':relative,'work_relative':work,'solve_s':solve_s,'rate_s_inverse':bounds(rate),'regularized_samples':local_samples['regularized_samples']})
            (output/(name+'_iterations.json')).write_text(json.dumps(iteration_log,indent=2,allow_nan=False)+'\n')
            print(name,iteration+1,defect,relative,flush=True)
            if defect<=.05:
                break
            if iteration+1<iterations:
                current=np.exp(.5*np.log(current)+.5*np.log(updated))
        if max(relative,work)>=1e-10:
            records[name]=failure | {'iterations':iteration_log,'constitutive_gate_pass':False}
            continue
        records[name]={'linear_residual_relative':relative,'work_relative':work,'membrane_dissipation_W':membrane,
                       'basal_dissipation_W':basal,'external_power_W':external,'solve_s':solve_s,
                       'velocity_m_per_year':bounds(np.linalg.norm(v,axis=1)*SECONDS_PER_YEAR),
                       'Euler_velocity_mismatch_m_per_year':bounds(mismatch),'equivalent_strain_rate_s_inverse':bounds(rate),
                       'updated_to_reference_secant_ratio':bounds(1/ratio),'iterations':iteration_log,'regularization_enabled':regularize,
                       'nodes_outside_5_percent_constitutive_gate':int(np.count_nonzero(abs(ratio-1)>.05)),
                       'constitutive_gate_pass':bool(np.max(abs(ratio-1))<=.05)}
        np.savez_compressed(output/(name+'.npz'),velocity_m_s=v,equivalent_strain_rate_s_inverse=rate)
    record={'scope':'CONDITIONAL_GLOBAL_MEMBRANE_EQUILIBRIUM_SCREEN','spherical_inventory':spherical is not None,'diagonal_equilibration':not regularize and equilibrate,'assumptions':{'crust':'R35 quartz-bearing analogue on continental codes; R34 Columbia dry diabase comparator on oceanic codes','mantle':'R35 dry olivine law','basal':'R35 1e19 Pa s over 70 km; stationary or areally projected Euler reference','interface':'continuous velocity on authentic SOURCE topology, no explicit fault slip','viscosity':('R35 secant regularization retained for diagnostic comparison' if regularize else 'Raw positive-rate law, no secant clipping; global physical validity still unqualified')},'nodes':len(ll),'triangles':len(faces),'integrated_viscosity_Pa_s_m':bounds(eta), 'samples':sample,'constitutive_s':constitutive_s,'assembly_s':assembly_s,'matrix_nnz':A.nnz,'cases':records,'wall_s':time.monotonic()-begin,'peak_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'qualified_physical_time_s':0}
    (output/'mechanical.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]) if len(sys.argv)>3 else 1, 'raw' not in sys.argv[4:],Path(sys.argv[5]) if len(sys.argv)>5 else None,Path(sys.argv[6]) if len(sys.argv)>6 and sys.argv[6]!='-' else None, 'unscaled' not in sys.argv[7:])
