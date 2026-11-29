import json,itertools
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from provider import Provider,SLB_2011,ROOT,ADD,DomainError
FE=json.loads(Path(__file__).with_name('fe_mantle_addendum.json').read_text())
class FeProvider(Provider):
 phase_names=ADD['mantle']['endmembers']+FE['new_endmembers']
 def __init__(self,fe=.2):self.fe=fe;super().__init__(1000,1.2)
 def _vertices(self):
  rows=self.groups['mantle'];A=np.array([[r['formula'].get(e,0) for r in rows] for e in ['Mg','Fe','Si']]);b=np.array([self.mgsi,self.mgsi*self.fe/(1-self.fe),1.]);vertices=[]
  for size in [1,2,3]:
   for indices in itertools.combinations(range(len(rows)),size):
    a=A[:,indices];x=np.linalg.lstsq(a,b,rcond=None)[0]
    if min(x)>=-1e-12 and np.max(abs(a@x-b))<1e-10:
     v=np.zeros(len(rows));v[list(indices)]=np.maximum(x,0);vertices.append(v)
  assert vertices;v=np.array(vertices);assert np.max(abs(v@A.T-b))<1e-10
  oxygen=np.array([r['formula'].get('O',0) for r in rows]);assert np.max(abs(v@oxygen-(b[0]+b[1]+2)))<1e-10
  return v
 def load(fe=.2):
  if fe not in [.1,.2,.3]:raise DomainError('UNFROZEN_FE_COMPOSITION')
  folder=ROOT/'fe_qualification_attempt01';audit=json.loads((folder/'RESULT.json').read_text());assert audit['status']=='PASS'
  obj=FeProvider.__new__(FeProvider);base=Provider.load(1000);obj.__dict__.update(base.__dict__);obj.fe=fe
  for name in FE['new_endmembers']:
   m=getattr(SLB_2011,name)();d=np.load(folder/'tables'/(name+'.npz'));obj.groups['mantle'].append({'name':name,'mineral':m,'spline':CubicSpline(d['P'],d['properties'],axis=0,extrapolate=False),'grid':d['P'],'values':d['properties'],'mass':m.params['molar_mass'],'formula':m.params['formula']})
  obj.vertices=obj._vertices();return obj
if __name__=='__main__':
 import time,sys,traceback
 out=ROOT/'fe_qualification_attempt01';out.mkdir(exist_ok=False);result={'status':'FAILED','tests':[],'prior_qualification_reservation':1900}
 try:
  p=FeProvider();p.save(out/'tables');result['independent_holdouts']=len(p.holdouts)
  for row in p.groups['mantle']:
   if row['name'] not in FE['new_endmembers']:continue
   m=row['mineral'];P=30e9;T=1000.;dp=1e5;dt=.01;m.set_state(P,T);V=m.molar_volume;S=m.molar_entropy;Cp=m.molar_heat_capacity_p;K=m.isothermal_bulk_modulus_reuss
   m.set_state(P+dp,T);gp=m.molar_gibbs;vp=m.molar_volume
   m.set_state(P-dp,T);gm=m.molar_gibbs;vm=m.molar_volume
   m.set_state(P,T+dt);gtp=m.molar_gibbs;sp=m.molar_entropy
   m.set_state(P,T-dt);gtm=m.molar_gibbs;sm=m.molar_entropy
   errors={'G_P':abs((gp-gm)/(2*dp)/V-1),'G_T':abs(-(gtp-gtm)/(2*dt)/S-1),'Cp':abs(T*(sp-sm)/(2*dt)/Cp-1),'K':abs(-V*(2*dp)/(vp-vm)/K-1)};result['tests'].append({'phase':row['name'],'errors':errors,'pass':bool(max(errors.values())<=1e-4)})
  result['qualification_points_upper_bound']=1900+len(p.holdouts)+5*len(result['tests']);assert result['qualification_points_upper_bound']<=4096
  result['status']='PASS' if all(t['pass'] for t in result['tests']) else 'DERIVATIVE_FAILED'
 except Exception as e:result['error']=repr(e);result['traceback']=traceback.format_exc()
 (out/'RESULT.json').write_text(json.dumps(result,indent=2));print(json.dumps(result));sys.exit(0 if result['status']=='PASS' else 1)
