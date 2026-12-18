"""Independent readback of static R40 evidence and inherited R39 lineage."""
from pathlib import Path
import json
import sys

import numpy as np
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from arcana_g47_archive import verify as verify_archive
from global_initialization import SOURCE, PRE, RADIUS, G, read, sha


def main(work, report):
    init=read(work/'stock_conserving/initialization.json')
    mesh=load_canonical_mesh(SOURCE)
    assert mesh.normalized_sha256==init['geometry_sha256']
    for key,value in init['source_hashes'].items():
        assert sha(SOURCE/key)==value
    with np.load(work/'stock_conserving/conditional_columns.npz') as data:
        assert np.array_equal(data['source_triangles'],mesh.triangles)
        assert np.array_equal(data['plate_ids'],mesh.triangle_plate_id)
        h=data['source_elevation_m'];solid=np.asarray(data['nodal_area_m2'],dtype=np.longdouble)/RADIUS**2
    report_sphere=read(work/'spherical/inventory.json')
    state=work/'spherical/spherical_columns.npz'
    assert sha(state)==report_sphere['state_sha256']
    with np.load(state) as data:
        z,a,b,sea=(np.asarray(data[k],dtype=np.longdouble) for k in ('roof_radius_m','moho_radius_m','lab_radius_m','sea_radius_m'))
        density=[np.asarray(data[k],dtype=np.longdouble) for k in ('crust_density_kg_m3','mantle_density_kg_m3','water_density_kg_m3','asthenosphere_density_kg_m3')]
        p=data['basal_pressure_Pa']
    names=read(SOURCE/(PRE+'.json'))['field_order']
    pre=dict(zip(names,np.loadtxt(SOURCE/(PRE+'.dat'),skiprows=1).T,strict=True))
    for name,rho in zip(('crust_density_kg_m3','mantle_density_kg_m3','rho_water_kg_m3','rho_asthenosphere_kg_m3'),density,strict=True):
        assert np.array_equal(rho,pre[name])
    ref=np.longdouble(RADIUS-250000);top=np.asarray(RADIUS+h,dtype=np.longdouble)
    moho=top-pre['crust_thickness_m'];lab=moho-pre['mantle_lithosphere_thickness_m']
    def mass(top,moho,lab,sea):
        return np.array([solid@(rho*(hi**3-lo**3)/3) for lo,hi,rho in zip((moho,lab,top,ref),(top,moho,np.maximum(top,sea),lab),density)],dtype=np.longdouble)
    original=mass(top,moho,lab,RADIUS);candidate=mass(z,a,b,sea)
    err=float(np.max(abs(candidate/original-1)))
    assert err<1e-10
    rc,rm,rw,ra=density
    independent_pressure=G*(rc*(z-a)+rm*(a-b)+rw*np.maximum(sea-z,0)+ra*(b-ref))
    pressure_err=float(np.max(abs(independent_pressure/p-1)))
    assert pressure_err<1e-12
    contact={}
    for width in (100000,300000,1000000):
        path=work/'contact'/f'width_{width}.npz'
        with np.load(path) as data:
            weights=data['weights'];v=data['basal_reference_m_s']
        assert weights.shape==(64442,12) and v.shape==(64442,2)
        assert np.isfinite(v).all() and np.min(weights)>=0
        assert np.max(abs(weights.sum(axis=1)-1))<1e-14
        contact[str(width)]=sha(path)
    material=read(work/'material/material.json')
    mechanics=read(work/'nonlinear/mechanical.json')
    raw=read(work/'raw_scaled/mechanical.json')
    elastic=read(work/'elastic/elastic.json')
    assert all(r['constitutive_gate_pass'] for r in mechanics['cases'].values())
    assert all(r['nodes_outside_raw_5_percent_gate']>0 for r in material['cases'].values())
    assert all(r['status']=='REJECT_MECHANICAL_BALANCE' and not r['constitutive_gate_pass'] for r in raw['cases'].values())
    assert not elastic['coulomb_gate_pass']
    parent=Path(__file__).resolve().parents[2].parent/'ARCANA_R6_T0_R39_DELIVERY_NEW01'
    parent_root=parent/'fair-fresh-restore/R6_T0_P1R39_20261218_NEW01'
    inventory=verify_archive(parent_root)
    assert inventory['files']==1007
    parent_receipt=read(Path(__file__).resolve().parents[1]/'r6_t0_r39/receipt.json')
    assert parent_receipt['clock_s']==16.691298790960253
    assert inventory['manifest_sha256']==parent_receipt['archives']['fair']['manifest_sha256']
    result={'verdict':'PASS_SCOPED_EVIDENCE_R40_GLOBAL_PHYSICAL_ADMISSION_BLOCKED',
            'source_nodes':len(mesh.vertices_lat_lon),'source_triangles':len(mesh.triangles),'spherical_mass_relative_independent':err,
            'spherical_pressure_relative_independent':pressure_err,'contact_archive_sha256':contact,
            'R39_parent_manifest_sha256':inventory['manifest_sha256'],'R39_regional_checkpoint':parent_receipt['last_checkpoint'],
            'R39_regional_clock_s':parent_receipt['clock_s'],'inherited_histories':44,
            'global_physical_time_s':0,'physical_accepted_steps':0,'physical_rejected_steps':0,
            'one_year':'NOT_REACHED','ten_years':'NOT_REACHED','canonical_WORLD_HISTORY_advances':0,'M01':0}
    report.write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
