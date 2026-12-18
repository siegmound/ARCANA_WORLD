"""SOURCE-wide conditional hydrostatic initialization and interface audit.

Uses the R34 GPE operator and R39 geometry. Does not advance a clock or
assign the numerical PRE owner as geological truth.
"""
from pathlib import Path
import hashlib
import json
import resource
import sys
import time

import numpy as np
from scipy.optimize import brentq
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from arcana_worldsim.r6.shellset_mesh.feg import parse_feg
from arcana_worldsim.r6.shellset_mesh.coordinates import prove_rigid_runtime_frame
from experiments.plate58_deforming_explore_v1.g3_gpe_hydrostatic import column_hydrostatics
from scaling import element_batch, RADIUS, SOURCE
from physical_inputs import FEG, PRE, R32
from arcana_worldsim.r6.int0a_pipeline import SECONDS_PER_YEAR

G = 9.82


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_text())


def bounds(x):
    return [float(np.min(x)), float(np.max(x))]


def main(output):
    started = time.monotonic()
    pins = read(R32 / 'regional.json')['source_sha256']
    names = [FEG + '.feg', PRE + '.dat', PRE + '.json',
             'R6_T0_VECTOR_PLATE_PARTITION_MANIFEST.json',
             'R6_T0_CANONICAL_PLATE_KINEMATICS.json']
    for name in names:
        assert sha(SOURCE / name) == pins[name]
    mesh = load_canonical_mesh(SOURCE)
    deck = parse_feg((SOURCE / names[0]).read_text(), mode='SHELLS_READY')
    faces = mesh.triangles - 1
    assert np.array_equal(np.array([e.node_ids for e in deck.elements]), mesh.triangles)
    ll = np.array([(n.latitude_deg, n.longitude_deg) for n in deck.nodes])
    frame = prove_rigid_runtime_frame(mesh.vertices_lat_lon, ll, mesh.triangles)
    assert frame["all_checks_pass"]
    ll = mesh.vertices_lat_lon
    h = np.array([n.elevation_m for n in deck.nodes])
    meta = read(SOURCE / names[2])
    table = np.loadtxt(SOURCE / names[1], skiprows=1)
    assert np.isfinite(table).all()
    assert np.array_equal(table[:, 0], np.arange(1, len(h) + 1))
    pre = dict(zip(meta['field_order'], table.T, strict=True))
    _, area, deficit = element_batch(ll, faces)
    assert abs(area.sum() / (4 * np.pi * RADIUS**2) - 1) < 1e-10
    nodal_area = np.bincount(faces.ravel(), np.repeat(area / 3, 3), minlength=len(h))
    assert np.all(nodal_area > 0)
    c, m, rc, rm, ra, rw = (pre[key] for key in (
        'crust_thickness_m', 'mantle_lithosphere_thickness_m', 'crust_density_kg_m3',
        'mantle_density_kg_m3', 'rho_asthenosphere_kg_m3', 'rho_water_kg_m3'))
    assert np.all(np.stack([c, m, rc, rm, ra, rw]) > 0)
    assert np.all(ra > rw)
    assert np.max(abs(pre['lab_depth_m'] - c - m)) < 1e-8
    # R35 used -200 km. Select the next 50 km increment that lies below
    # every SOURCE LAB; test a deeper reference independently.
    shallow = -50000 * (np.floor(-np.min(h-c-m)/50000) + 1)
    water_stock = float(nodal_area @ (rw * np.maximum(-h, 0)))

    def column(z, reference, densities, sea_level=0.):
        crust, mantle, asth = densities
        moho, base = z-c, z-c-m
        w = np.maximum(sea_level-z, 0)
        pressure = G*(crust*c + mantle*m + asth*(base-reference) + rw*w)
        moment = G/2*(crust*((z-reference)**2-(moho-reference)**2)
                      + mantle*((moho-reference)**2-(base-reference)**2)
                      + asth*(base-reference)**2
                      + rw*np.where(z < sea_level, (sea_level-reference)**2-(z-reference)**2, 0))
        return pressure, moment

    def compensate(reference, densities):
        crust, mantle, asth = densities
        p0 = G*(crust*c + mantle*m + asth*(-c-m-reference))
        def height(pressure):
            return (pressure-p0)/(G*np.where(pressure < p0, asth-rw, asth))
        def water_residual(pressure):
            return float(nodal_area @ (rw*np.maximum(-height(pressure), 0)) / water_stock - 1)
        target = brentq(water_residual, float(p0.min()-1e9), float(p0.max()+1e9), xtol=1e-4)
        z = height(target)
        p, u = column(z, reference, densities)
        assert np.min(z-c-m-reference) > 0
        assert np.max(abs(p-target))/target < 1e-12
        assert abs(water_residual(target)) < 1e-10
        return z, p, u, target, water_residual(target)

    nominal = (rc, rm, ra)
    # PRE authorial material sensitivity ranges. Mantle/asthenosphere vary
    # together as in the original shared reference; no distribution assumed.
    lower = (np.where(pre['crust_material_code'] == 1, 2700., 2850.),
             np.full(len(h), 3200.), np.full(len(h), 3200.))
    upper = (np.where(pre['crust_material_code'] == 1, 2900., 2930.),
             np.full(len(h), 3400.), np.full(len(h), 3400.))
    scenarios = {}
    arrays = {'source_elevation_m':h, 'face_area_m2':area, 'nodal_area_m2':nodal_area,
              'source_triangles':mesh.triangles, 'plate_ids':mesh.triangle_plate_id}
    for reference in (shallow, shallow-50000):
        p, u = column(h, reference, nominal)
        for i in np.linspace(0, len(h)-1, 23, dtype=int):
            scalar = column_hydrostatics({key: float(value[i]) for key, value in pre.items()}, h[i],
                                         gravity_m_s2=G, reference_elevation_m=reference)
            assert abs(scalar['gpe_J_m2']/u[i]-1) < 1e-12
            assert abs(scalar['hydrostatic_normal_pressure_Pa']/p[i]-1) < 1e-12
        for label, densities in [('nominal', nominal), ('lower_reference', lower), ('upper_reference', upper)]:
            z, q, v, target, water_error = compensate(reference, densities)
            key = f'{int(reference)}_{label}'
            scenarios[key] = {'basis':'constant-gravity PRE planar-column reference, fixed rock thickness and areal mass',
                              'target_pressure_Pa':target,'water_stock_relative_residual':water_error,
                              'normal_relative_residual':float(np.max(abs(q-target))/target),
                              'source_basal_pressure_Pa':bounds(p), 'source_GPE_J_m2':bounds(u),
                              'compensated_elevation_m':bounds(z), 'elevation_change_m':bounds(z-h),
                              'compensated_GPE_J_m2':bounds(v),
                              'wet_dry_switch_nodes':int(np.count_nonzero((h<0)!=(z<0))),
                              'asthenosphere_areal_stock_change_kg':float(nodal_area @ (densities[2]*(z-h)))}
            # Second candidate permits an authorial sea-level adjustment.
            # With spatially constant asthenosphere reference density, adding
            # the same shift to rock heights and the water datum conserves
            # water and makes the integrated asthenosphere stock unchanged.
            sea_shift = -float(nodal_area @ (densities[2]*(z-h))) / float(nodal_area @ densities[2])
            adjusted = z+sea_shift
            pressure2, moment2 = column(adjusted, reference, densities, sea_shift)
            if np.min(adjusted-c-m-reference) > 0:
                total_asth = float(nodal_area @ (densities[2]*(h-c-m-reference)))
                delta_asth = float(nodal_area @ (densities[2]*(adjusted-h)))
                target2 = target + G*float(densities[2][0])*sea_shift
                assert np.max(abs(pressure2-target2))/target2 < 1e-12
                assert abs(delta_asth)/total_asth < 1e-12
                scenarios[key]['stock_conserving_sea_level_alternative'] = {
                    'sea_level_m':sea_shift,'pressure_Pa':target2,
                    'asthenosphere_stock_relative_residual':delta_asth/total_asth,
                    'water_stock_relative_residual':water_error,
                    'rock_elevation_change_m':bounds(adjusted-h),
                    'GPE_J_m2':bounds(moment2), 'minimum_asth_thickness_m':float(np.min(adjusted-c-m-reference))}
                arrays[key+'_stock_conserving_gpe_J_m2'] = moment2
                arrays[key+'_stock_conserving_elevation_m'] = adjusted
            else:
                scenarios[key]['stock_conserving_sea_level_alternative'] = {
                    'status':'REJECT_REFERENCE_INTERSECTS_LAB', 'sea_level_m':sea_shift,
                    'minimum_asth_thickness_m':float(np.min(adjusted-c-m-reference))}
            arrays[key+'_elevation_m'] = z
            arrays[key+'_gpe_J_m2'] = v
    boundary = read(SOURCE / 'R6_T0_SHARED_BOUNDARY_STATE_MANIFEST.json')
    segments = boundary['segments']
    normal = np.array([b['relative_normal_velocity_m_per_year'] for b in segments])
    tangential = np.array([b['relative_tangential_velocity_m_per_year'] for b in segments])
    lengths = np.array([b['length_m'] for b in segments])
    assert len(segments) == len(mesh.boundary_edge_nodes) == 1983
    assert {b['boundary_id'] for b in segments} == set(mesh.boundary_ids)
    np.savez_compressed(output / 'conditional_columns.npz', **arrays)
    record = {'scope':'GLOBAL_SOURCE_CONDITIONAL_T0_HYDROSTATIC_SCREEN',
              'source_hashes':{name:pins[name] for name in names},
              'FEG_runtime_frame':frame, 'geometry_sha256':mesh.normalized_sha256,'nodes':len(h),'triangles':len(faces),
              'plates':{str(k):int(np.count_nonzero(mesh.triangle_plate_id==k)) for k in range(12)},
              'area_m2':float(area.sum()),'facet_area_deficit':deficit,
              'FEG_fault_elements':len(deck.faults),'PRE_mixed_support_nodes':int(np.count_nonzero(pre['mixed_support'])),
              'source_elevation_m':bounds(h),'source_LAB_elevation_m':bounds(h-c-m),
              'material_codes':{key:np.unique(pre[key]).tolist() for key in ('crust_material_code','mantle_material_code')},
              'crust_P_at_moho_Pa':bounds(G*rc*c),'mantle_P_at_LAB_Pa':bounds(G*(rc*c+rm*m)),
              'surface_temperature_K':bounds(pre['surface_temperature_k']),
              'moho_temperature_K':bounds(pre['moho_temperature_k']), 'LAB_temperature_K':bounds(pre['lab_temperature_k']),
              'source_planar_water_stock_kg':water_stock,
              'interface':{'manifest_sha256':sha(SOURCE/'R6_T0_SHARED_BOUNDARY_STATE_MANIFEST.json'),
                           'segments':len(segments),'junctions':len(boundary['junctions']),
                           'normal_jump_m_per_year':bounds(normal),'tangential_jump_m_per_year':bounds(tangential),
                           'opening_segments':int(np.count_nonzero(normal>0)), 'closing_segments':int(np.count_nonzero(normal<0)),
                           'opening_area_m2_per_year':float(lengths @ np.maximum(normal,0)),
                           'closing_area_m2_per_year':float(lengths @ np.maximum(-normal,0)),
                           'welded_exact_Euler_incompatible_segments':int(np.count_nonzero(np.hypot(normal,tangential)>1e-9))},
              'hydrostatic_candidates':scenarios,'year_s':SECONDS_PER_YEAR,
              'qualified_physical_time_s':0, 'M01':0,'canonical_ADVANCE':0,
              'wall_s':time.monotonic()-started,'peak_process_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
              'state_file_sha256':sha(output/'conditional_columns.npz')}
    (output/'initialization.json').write_text(json.dumps(record, indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
