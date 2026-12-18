"""Conservative spherical-column reconstruction on the R40 SOURCE support.

The pressure law retains the R34 constant-gravity assumption; volumes and
potential energy use spherical radial integrals instead of planar stocks.
"""
from pathlib import Path
import json
import resource
import sys
import time

import numpy as np
from scipy.optimize import root
from global_initialization import SOURCE, PRE, RADIUS, G, SECONDS_PER_YEAR, bounds, read, sha


def volume(a,b):
    return (b-a)*(a*a+a*b+b*b)/3


def energy(a,b,rho,reference):
    d=b-a
    return G*rho*((a-reference)*volume(a,b)+a*a*d*d/2+2*a*d**3/3+d**4/4)


def main(output, initial):
    started=time.monotonic()
    names=read(SOURCE/(PRE+'.json'))['field_order']
    pre=dict(zip(names,np.loadtxt(SOURCE/(PRE+'.dat'),skiprows=1).T,strict=True))
    assert sha(initial/'conditional_columns.npz') == read(initial/'initialization.json')['state_file_sha256']
    with np.load(initial/'conditional_columns.npz') as data:
        h=data['source_elevation_m']; solid=data['nodal_area_m2']/RADIUS**2
        estimate=data['-250000_nominal_stock_conserving_elevation_m']
    top=RADIUS+h; sea=RADIUS; reference=RADIUS-250000
    c=pre['crust_thickness_m']; m=pre['mantle_lithosphere_thickness_m']
    rc=pre['crust_density_kg_m3']; rm=pre['mantle_density_kg_m3']; ra=pre['rho_asthenosphere_kg_m3']; rw=pre['rho_water_kg_m3']
    moho=top-c; lab=moho-m
    vc=volume(moho,top); vm=volume(lab,moho)
    vw=volume(top,np.maximum(top,sea)); va=volume(reference,lab)
    original=np.array([solid@(rc*vc),solid@(rm*vm),solid@(rw*vw),solid@(ra*va)])

    def evaluate(p,level,z):
        roof=RADIUS+z
        lower=np.cbrt(roof**3-3*vc)
        bottom=np.cbrt(lower**3-3*vm)
        pressure=G*(rc*(roof-lower)+rm*(lower-bottom)+ra*(bottom-reference)+rw*np.maximum(level-roof,0))
        return pressure,roof,lower,bottom

    def solve_columns(pressure,level):
        low=estimate-50000; high=estimate+50000
        assert np.all(evaluate(pressure,level,low)[0]<pressure)
        assert np.all(evaluate(pressure,level,high)[0]>pressure)
        for _ in range(52):
            mid=(low+high)/2
            p,*_=evaluate(pressure,level,mid)
            low=np.where(p<pressure,mid,low);high=np.where(p>=pressure,mid,high)
        p,z,a,b=evaluate(pressure,level,(low+high)/2)
        return p,z,a,b

    def inventory(roof,lower,bottom,level):
        return np.array([solid@(rc*volume(lower,roof)),solid@(rm*volume(bottom,lower)),
                         solid@(rw*volume(roof,np.maximum(roof,level))),solid@(ra*volume(reference,bottom))])

    def residual(x):
        pressure=x[0]*1e9; level=RADIUS+x[1]*1000
        _,z,a,b=solve_columns(pressure,level)
        return (inventory(z,a,b,level)/original-1)[2:]

    solution=root(residual,[7.957756023813141,-.07054489357293853],tol=1e-10)
    assert solution.success, solution.message
    pressure=solution.x[0]*1e9; level=RADIUS+solution.x[1]*1000
    p,z,a,b=solve_columns(pressure,level)
    assert np.min(b)>reference
    stocks=inventory(z,a,b,level)
    errors=(stocks-original)/original
    assert np.max(abs(errors))<1e-10
    p_error=float(np.max(abs(p-pressure))/pressure)
    assert p_error<1e-12
    def ge(roof,lower,bottom,level):
        return energy(lower,roof,rc,reference)+energy(bottom,lower,rm,reference)+energy(reference,bottom,ra,reference)+energy(roof,np.maximum(roof,level),rw,reference)
    before=ge(top,moho,lab,sea);after=ge(z,a,b,level)
    # Volume/pressure closure is a static candidate. Work associated with
    # changing from numerical FEG support has not been posted to a history.
    np.savez_compressed(output/'spherical_columns.npz',roof_radius_m=z,moho_radius_m=a,lab_radius_m=b,
                        sea_radius_m=level,solid_angle_sr=solid,basal_pressure_Pa=p,
                        column_potential_energy_J_sr=after,crust_density_kg_m3=rc,mantle_density_kg_m3=rm,
                        asthenosphere_density_kg_m3=ra,water_density_kg_m3=rw)
    result={'scope':'SPHERICAL_CONSERVATIVE_CONDITIONAL_T0','mass_owners':['crust','mantle_lithosphere','water','asthenosphere_above_reference'],
            'source_mass_kg':original.tolist(),'candidate_mass_kg':stocks.tolist(),'relative_mass_residuals':errors.tolist(),
            'normal_pressure_Pa':pressure,'normal_relative_residual':p_error,'sea_level_m':float(level-RADIUS),
            'elevation_change_m':bounds(z-top),'crust_thickness_change_m':bounds((z-a)-c),
            'mantle_thickness_change_m':bounds((a-b)-m),'minimum_asthenosphere_thickness_m':float(np.min(b-reference)),
            'potential_energy_before_J':float(solid@before),'potential_energy_after_J':float(solid@after),
            'potential_energy_difference_J':float(solid@(after-before)),
            'energy_scope':'gravitational only; no physical transition or work closure claimed',
            'year_s':SECONDS_PER_YEAR,'qualified_physical_time_s':0,'wall_s':time.monotonic()-started,
            'peak_RSS_KiB':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'state_sha256':sha(output/'spherical_columns.npz')}
    (output/'inventory.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    main(Path(sys.argv[1]),Path(sys.argv[2]))
