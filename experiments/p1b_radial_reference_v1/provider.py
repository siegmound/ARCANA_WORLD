"""Source-pinned reduced chemistry provider; never a canonical T0 material."""
import sys,json,itertools
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicSpline
from acquire import ROOT,sha
CON=json.loads(Path(__file__).with_name('execution_contract.json').read_text())
ADD=json.loads(Path(__file__).with_name('provider_domain_addendum.json').read_text())
assert sha(ROOT/'provider_domain_addendum.json')==sha(Path(__file__).with_name('provider_domain_addendum.json'))
sys.dont_write_bytecode=True
assert sha(ROOT/'execution_contract.json')==sha(Path(__file__).with_name('execution_contract.json'))
prep=json.loads((ROOT/'PROVIDER_PREPARATION.json').read_text())
for patch in prep['patches']:assert sha(ROOT/'runtime/burnman-2.1'/patch['path'])==patch['new_sha256'],'PROVIDER_PATCH_BINDING'
repair=json.loads(Path(__file__).with_name('brosh_derivative_addendum.json').read_text())
assert sha(ROOT/'runtime/burnman-2.1/burnman/eos/brosh_calphad.py')==repair['candidate_sha256'],'BROSH_SOURCE_BINDING'
sys.path[:0]=[str(ROOT/'runtime/dependencies'),str(ROOT/'runtime/burnman-2.1')]
from burnman.minerals import SLB_2011,SE_2015
FIELDS=['molar_gibbs','molar_volume','isothermal_bulk_modulus_reuss','molar_heat_capacity_p','thermal_expansivity','molar_enthalpy','molar_entropy']
class DomainError(ValueError):pass
class Provider:
 def __init__(self,T,mgsi=1.2):
  if T not in ADD['cases']['temperature_sensitivities_K'] or not .9<=mgsi<=1.5:raise DomainError('UNFROZEN_T_OR_X')
  self.volume_root_qualified=False;self.T=T;self.mgsi=mgsi;self.groups={};self.rejections=[];self.holdouts=[];self.constructed_states=0
  for group,names,module,pmax in [('mantle',getattr(self,'phase_names',ADD['mantle']['endmembers']),SLB_2011,150e9),('core',['bcc_iron','fcc_iron','hcp_iron','liquid_iron'],SE_2015,365e9)]:
   minerals=[getattr(module,n)() for n in names];rows=[]
   for mineral,name in zip(minerals,names):
    success=False
    for nodes in [129,257,513]:
     grid=np.expm1(np.linspace(0,np.log1p(pmax/1e9),nodes))*1e9;grid[-1]=pmax
     vals=[]
     try:
      for p in grid:
       mineral.set_state(float(p),T);vals.append([float(getattr(mineral,f)) for f in FIELDS]);self.constructed_states+=1
      vals=np.array(vals)
      if not np.isfinite(vals).all() or np.any(vals[:,1:4]<=0):raise DomainError('NONPOSITIVE_V_K_CP')
      spline=CubicSpline(grid,vals,axis=0,extrapolate=False);errs=[]
      # Nine log-distributed independent points per construction attempt.
      for p in np.expm1(np.linspace(.023,np.log1p(pmax/1e9)-.017,9))*1e9:
       mineral.set_state(float(p),T);direct=np.array([float(getattr(mineral,f)) for f in FIELDS]);pred=spline(p)
       err=abs(pred[1]-direct[1])/direct[1];errs.append(err)
       self.holdouts.append({'phase':name,'P_Pa':float(p),'T_K':T,'nodes':nodes,'rho_interpolation_relative':float(err)})
      if max(errs)<=CON['tolerances']['EOS_independent_reference_relative']:
       success=True;break
      self.rejections.append({'phase':name,'T':T,'nodes':nodes,'reason':'INTERPOLATION_TOLERANCE','max_rho_error':max(errs)})
     except Exception as e:
      self.rejections.append({'phase':name,'T':T,'nodes':nodes,'reason':repr(e)});break
    if not success:raise DomainError('UNQUALIFIED_TABLE '+name+' '+str(self.rejections[-1]))
    rows.append({'name':name,'mineral':mineral,'spline':spline,'grid':grid,'values':vals,'mass':mineral.params['molar_mass'],'formula':mineral.params['formula']})
   self.groups[group]=rows
  self.vertices=self._vertices()
 def _vertices(self):
  rows=self.groups['mantle'];A=np.array([[r['formula'].get(e,0) for r in rows] for e in ['Mg','Si']]);b=np.array([self.mgsi,1.]);vertices=[]
  for size in [1,2]:
   for indices in itertools.combinations(range(len(rows)),size):
    a=A[:,indices];x=np.linalg.lstsq(a,b,rcond=None)[0]
    if min(x)>=-1e-12 and np.max(abs(a@x-b))<1e-10:
     v=np.zeros(len(rows));v[list(indices)]=np.maximum(x,0);vertices.append(v)
  assert vertices
  v=np.array(vertices);assert np.max(abs(v@A.T-b))<1e-10
  return v
 def state(self,P,group):
  pmax=150e9 if group=='mantle' else 365e9
  if not np.isfinite(P) or P<0 or P>pmax:raise DomainError('EOS_DOMAIN '+str((P,group)))
  rows=self.groups[group];data=np.array([r['spline'](P) for r in rows]);G=data[:,0]
  if group=='core':weights=np.eye(len(rows))[np.argmin(G)]
  else:weights=self.vertices[np.argmin(self.vertices@G)]
  mass=sum(w*r['mass'] for w,r in zip(weights,rows));V=weights@data[:,1];K=V/(weights@(data[:,1]/data[:,2]));cp=(weights@data[:,3])/mass
  if min(mass,V,K,cp)<=0:raise DomainError('NONPOSITIVE_STATE')
  phase='+'.join(r['name'] for w,r in zip(weights,rows) if w>1e-9)
  return {'rho':mass/V,'K_Pa':K,'cp_J_kg_K':cp,'alpha_K_inv':(weights@(data[:,1]*data[:,4]))/V,'h_J_kg':(weights@data[:,5])/mass,'s_J_kg_K':(weights@data[:,6])/mass,'G_J_kg':(weights@G)/mass,'phase':phase,'weights':weights}
 def save(self,folder):
  folder.mkdir(exist_ok=False)
  for group,rows in self.groups.items():
   for row in rows:np.savez_compressed(folder/(row['name']+'.npz'),P=row['grid'],properties=row['values'])
  (folder/'AUDIT.json').write_text(json.dumps({'T_K':self.T,'Mg_Si':self.mgsi,'holdouts':self.holdouts,'rejected_constructions':self.rejections,'constructed_states':self.constructed_states,'full_T0_provider_qualified':False},indent=2))
 def load(T,mgsi=1.2):
  """Load only a passed independent qualification's tables; no reconstruction."""
  if T not in ADD['cases']['temperature_sensitivities_K'] or not .9<=mgsi<=1.5:raise DomainError('UNFROZEN_T_OR_X')
  source=ROOT/'qualification_attempt03'
  for gate in ['INDEPENDENT_EOS.json','BOUNDARY_SAFE_DERIVATIVES.json','GIBBS_HOLDOUTS.json']:assert json.loads((ROOT/gate).read_text())['status']=='PASS','PROVIDER_QUALIFICATION_GATE'
  report=json.loads((source/'RESULT.json').read_text());assert report['status']=='PASS'
  obj=Provider.__new__(Provider);obj.volume_root_qualified=False;obj.T=T;obj.mgsi=mgsi;obj.groups={};obj.rejections=[];obj.holdouts=[];obj.constructed_states=0
  for group,names,module in [('mantle',ADD['mantle']['endmembers'],SLB_2011),('core',['bcc_iron','fcc_iron','hcp_iron','liquid_iron'],SE_2015)]:
   rows=[]
   for name in names:
    d=np.load(source/('tables_T'+str(T))/(name+'.npz'));m=getattr(module,name)();rows.append({'name':name,'mineral':m,'spline':CubicSpline(d['P'],d['properties'],axis=0,extrapolate=False),'grid':d['P'],'values':d['properties'],'mass':m.params['molar_mass'],'formula':m.params['formula']})
   obj.groups[group]=rows
  obj.vertices=obj._vertices();return obj
