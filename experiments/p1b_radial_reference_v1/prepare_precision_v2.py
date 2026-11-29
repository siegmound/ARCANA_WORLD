"""Freeze a stricter private SLB inversion trial, preserving v1 and all profiles."""
import json,difflib
from pathlib import Path
from acquire import ROOT,sha
src=ROOT/'runtime/burnman-2.1/burnman/eos/slb.py';old=src.read_text();new=old.replace('return opt.brentq(_delta_pressure, sol[0], sol[1], args=args)','return opt.brentq(_delta_pressure, sol[0], sol[1], args=args, xtol=V_0*1e-14, rtol=1e-13)').replace('_K_T, sol_K_T[0], sol_K_T[1], args=(temperature, params)','_K_T, sol_K_T[0], sol_K_T[1], args=(temperature, params), xtol=V_0*1e-14, rtol=1e-13')
assert old!=new
(ROOT/'slb_precision_v2_candidate.py').write_text(new);(ROOT/'SLB_PRECISION_V2.patch').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='private_v1/slb.py',tofile='private_v2/slb.py')))
a={'schema':'P1B_SLB_ROOT_PRECISION_V2_TRIAL_V1','frozen_before_evaluation':True,'reason':'v1 independent volume discrepancy1.22537e-8 passes1e-6reference but does not qualify frozen1e-10volume-root requirement; v1planet profiles remain diagnostics, not silently requalified','source_before_sha256':sha(src),'candidate_sha256':sha(ROOT/'slb_precision_v2_candidate.py'),'patch_sha256':sha(ROOT/'SLB_PRECISION_V2.patch'),'change':'Brent absolute toleranceV0*1e-14 and relative1e-13, same root equation, parameters, brackets and physical formulation','runtime':'new runtime_precision_v2; original privatev1 and source preserved','tolerances_unchanged':True,'tests':'51phase/temperature combinations x9interiorpressure points, raw inverse residual normalized bymax(P,K0)<=1e-10; independentBM3Debye12pointsVrelative<=1e-10; compare original inversion separately','qualification_points_reserved_upper_bound':930,'qualification_points_total_upper_bound':4024,'new_planet_cases':0,'new_ASPECT_calls':0,'full_T0_admission':False}
for p in [Path(__file__).with_name('slb_precision_v2_addendum.json'),ROOT/'slb_precision_v2_addendum.json']:
 with p.open('x') as f:json.dump(a,f,indent=2)
