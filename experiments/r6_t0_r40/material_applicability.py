"""Read back the actual global rates against the inherited material domains."""
from pathlib import Path
import json
import resource
import sys
import time

import numpy as np
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from global_initialization import SOURCE, PRE, G, bounds, read, sha
from mechanical_screen import column_properties


def main(output, initial, mechanics):
    start=time.monotonic()
    mesh=load_canonical_mesh(SOURCE);faces=mesh.triangles-1
    names=read(SOURCE/(PRE+'.json'))['field_order']
    pre=dict(zip(names,np.loadtxt(SOURCE/(PRE+'.dat'),skiprows=1).T,strict=True))
    with np.load(initial/'conditional_columns.npz') as data:
        areas=data['face_area_m2'];nodal_areas=data['nodal_area_m2']
    continental=pre['crust_material_code']==1
    c=pre['crust_thickness_m'];m=pre['mantle_lithosphere_thickness_m']
    rc=pre['crust_density_kg_m3'];rm=pre['mantle_density_kg_m3']
    counts={'continental_crust_sample_count':int(continental.sum())*100,
            'oceanic_crust_sample_count':int((~continental).sum())*100,'mantle_sample_count':len(c)*100,
            'continental_quartz_P_below_240MPa':0,'continental_quartz_P_240_to_560MPa':0,
            'continental_quartz_P_560_to_700MPa_gap':0,'continental_quartz_P_700_to_1600MPa_lab':0,
            'continental_quartz_P_above_1600MPa':0,'mantle_P_outside_1p8_to_8p8GPa':0}
    for frac in (np.arange(100)+.5)/100:
        p=G*rc*c*frac
        counts['continental_quartz_P_below_240MPa']+=int(np.count_nonzero(continental&(p<240e6)))
        counts['continental_quartz_P_240_to_560MPa']+=int(np.count_nonzero(continental&(p>=240e6)&(p<560e6)))
        counts['continental_quartz_P_560_to_700MPa_gap']+=int(np.count_nonzero(continental&(p>=560e6)&(p<700e6)))
        counts['continental_quartz_P_700_to_1600MPa_lab']+=int(np.count_nonzero(continental&(p>=700e6)&(p<=1600e6)))
        counts['continental_quartz_P_above_1600MPa']+=int(np.count_nonzero(continental&(p>1600e6)))
        p=G*(rc*c+rm*m*frac)
        counts['mantle_P_outside_1p8_to_8p8GPa']+=int(np.count_nonzero((p<1.8e9)|(p>8.8e9)))
    assert sum(counts[k] for k in counts if k.startswith('continental_quartz'))==counts['continental_crust_sample_count']
    evaluations={}
    for name in ('stationary_mantle','Euler_following_basal_reference'):
        with np.load(mechanics/(name+'.npz')) as data:
            rate=data['equivalent_strain_rate_s_inverse']
        nodal_rate=np.bincount(faces.ravel(),np.repeat(areas*rate/3,3),minlength=len(c))/nodal_areas
        raw,_=column_properties(pre,nodal_rate,False)
        clipped,sample=column_properties(pre,nodal_rate,True)
        ratio=clipped/raw
        evaluations[name]={'actual_element_rate_s_inverse':bounds(rate),'projected_nodal_rate_s_inverse':bounds(nodal_rate),
                           'clipped_to_raw_integrated_viscosity_ratio':bounds(ratio),
                           'nodes_outside_raw_5_percent_gate':int(np.count_nonzero(abs(ratio-1)>.05)),
                           'depth_samples_regularized':sample['regularized_samples'], 'depth_samples':sample['sample_count']}
    result={'scope':'ACTUAL_GLOBAL_DIAGNOSTIC_RATE_CONSTITUTIVE_DOMAIN_AUDIT','counts':counts,'cases':evaluations,
            'independent_source_domains':{'pressure_quartz':'R36 adjudicate.py, DOI 10.1029/2020JB021302',
                                          'olivine':'R36 adjudicate.py, DOI 10.1029/2018JB015853, joint direct test at 1373 K and 1e-5 s^-1',
                                          'diabase':'R34 r34_physical.py and R35 constitutive_check.py, full PRE joint domain unqualified',
                                          'water_phase_grain':'R37 short-time envelope, no global long-duration calibration'},
            'physical_material_gate':'FAIL_UNCALIBRATED_GLOBAL_JOINT_DOMAINS_AND_CONSTITUTIVE_REGULARIZATION',
            'wall_s':time.monotonic()-start,'peak_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}
    (output/'material.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]),Path(sys.argv[3]))
