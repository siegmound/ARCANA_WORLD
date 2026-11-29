"""Private tighter inversion only. No v1table/profile replacement or radial run."""
import sys,shutil,json,math,importlib.util
from pathlib import Path
from acquire import ROOT,sha
sys.dont_write_bytecode=True
add=json.loads(Path(__file__).with_name('slb_precision_v2_addendum.json').read_text());dst=ROOT/'runtime_precision_v2/burnman-2.1';assert not dst.exists();shutil.copytree(ROOT/'runtime/burnman-2.1',dst);candidate=ROOT/'slb_precision_v2_candidate.py';assert sha(candidate)==add['candidate_sha256'];shutil.copyfile(candidate,dst/'burnman/eos/slb.py')
sys.path[:0]=[str(ROOT/'runtime/dependencies'),str(dst)]
import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from burnman.minerals import SLB_2011
spec=importlib.util.spec_from_file_location('burnman.eos.arcana_slb_v1_control',ROOT/'runtime/burnman-2.1/burnman/eos/slb.py');original=importlib.util.module_from_spec(spec);spec.loader.exec_module(original)
base=json.loads(Path(__file__).with_name('provider_domain_addendum.json').read_text());fe=json.loads(Path(__file__).with_name('fe_mantle_addendum.json').read_text());checks=[];refs=[]
for T in [300.,1000.,1500.]:
 names=base['mantle']['endmembers']+(fe['new_endmembers'] if T==1000. else [])
 for name in names:
  m=getattr(SLB_2011,name)();p=m.params;control=getattr(original,type(m.method).__name__)()
  for P in np.expm1(np.linspace(.023,np.log1p(150)-.017,9))*1e9:
   v=m.method.volume(P,T,p);oldv=control.volume(P,T,p);res=abs(m.method.pressure(T,v,p)-P)/max(abs(P),p['K_0']);oldres=abs(control.pressure(T,oldv,p)-P)/max(abs(P),p['K_0']);checks.append({'phase':name,'T':T,'P':float(P),'v2_volume':float(v),'v1_volume':float(oldv),'v2_inverse_residual_relative':float(res),'v1_inverse_residual_relative':float(oldres),'pass':bool(res<=1e-10)})
for name in ['forsterite','periclase','mg_perovskite']:
 m=getattr(SLB_2011,name)();p=m.params
 def independent(x,T):
  f=(x**(-2/3)-1)/2;g=p['grueneisen_0'];a1=6*g;a2=-12*g+36*g*g-18*p['q_0']*g;sq=1+a1*f+.5*a2*f*f;theta=p['Debye_0']*math.sqrt(sq);gamma=(2*f+1)*(a1+a2*f)/(6*sq)
  def energy(t):
   y=theta/t;D=3/y**3*quad(lambda z:z**3/np.expm1(z),0,y,epsabs=1e-12,epsrel=1e-12)[0];return 3*p['n']*8.31446261815324*t*D
  return 1.5*p['K_0']*(x**(-7/3)-x**(-5/3))*(1+.75*(p['Kprime_0']-4)*(x**(-2/3)-1))+gamma/(p['V_0']*x)*(energy(T)-energy(300.))
 for T in [300.,1000.]:
  for P in [30e9,100e9]:
   x=brentq(lambda x:independent(x,T)-P,.3,1.2,xtol=1e-14,rtol=1e-14);m.set_state(P,T);error=abs(p['V_0']*x/m.molar_volume-1);refs.append({'phase':name,'P':P,'T':T,'relative_volume_error':float(error),'pass':bool(error<=1e-10)})
report={'status':'PASS' if all(c['pass'] for c in checks+refs) else 'FAILED','checks':checks,'independent_reference':refs,'max_v2_inverse_residual_relative':max(c['v2_inverse_residual_relative'] for c in checks),'max_v1_inverse_residual_relative':max(c['v1_inverse_residual_relative'] for c in checks),'max_independent_volume_relative':max(c['relative_volume_error'] for c in refs),'qualification_points_total_upper_bound':3094+2*len(checks)+len(refs),'v1_radial_results_reclassified':False,'new_radial_integrations':0,'full_T0_admitted':False,'runtime':str(dst),'runtime_slb_sha256':sha(dst/'burnman/eos/slb.py')};assert report['qualification_points_total_upper_bound']<=4096
with (ROOT/'SLB_PRECISION_V2_QUALIFICATION.json').open('x') as f:json.dump(report,f,indent=2)
print({k:v for k,v in report.items() if k not in ['checks','independent_reference']})
