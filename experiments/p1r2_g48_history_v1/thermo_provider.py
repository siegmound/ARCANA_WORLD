"""Native nonideal solution providers, version-separated. No canonical state API."""
from common import *
sys.path[:0]=[str(ROOTS['A']/'runtime/burnman-2.1'),str(OLD/'runtime/dependencies')]
assert sha(ROOTS['A']/'runtime/burnman-2.1/burnman/eos/slb.py')==CON['SLB_v2_sha256']
import numpy as np,importlib
from scipy.optimize import linprog,minimize
from burnman import Mineral
from burnman.utils.chemistry import atomic_masses
ADD=json.loads((CODE/'provider_addendum.json').read_text());ELEMENTS=ADD['element_order'];Rgas=8.31446261815324
FIELDS=['molar_gibbs','molar_volume','molar_entropy','molar_enthalpy','isothermal_bulk_modulus_reuss','molar_heat_capacity_p','thermal_expansivity']
def eligible(formula):
 if set(formula)-set(ELEMENTS+['O']):return False
 charge=2*(formula.get('Mg',0)+formula.get('Fe',0)+formula.get('Ca',0))+4*formula.get('Si',0)+3*formula.get('Al',0)+formula.get('Na',0)
 return abs(charge-2*formula.get('O',0))<1e-8
class Pool:
 def __init__(self,version,budget):
  self.version=version;self.budget=budget;self.module=importlib.import_module('burnman.minerals.'+version);self.groups=[];self.rejected=[];self.endmembers={};self.channels=[]
  for name in ADD['datasets'][version]['solution_classes']:
   phase=getattr(self.module,name)();allowed=[i for i,(m,_) in enumerate(phase.endmembers) if eligible(m.params['formula'])]
   if not allowed:self.rejected.append({'phase':name,'reason':'NO_FERROUS_SIX_COMPONENT_ENDMEMBERS'});continue
   self.groups.append({'name':name,'phase':phase,'allowed':allowed,'minerals':[phase.endmembers[i][0] for i in allowed]})
  # Pure phases not already represented by a solution endmember still compete.
  used={type(m).__name__ for g in self.groups for m in g['minerals']}
  for name in ['quartz','coesite','stishovite','seifertite','corundum','ca_perovskite']:
   cls=getattr(self.module,name,None)
   if cls is None:continue
   m=cls()
   if type(m).__name__ in used or not eligible(m.params['formula']):continue
   used.add(type(m).__name__);self.groups.append({'name':name,'phase':m,'allowed':[0],'minerals':[m]})
  offset=0
  for g in self.groups:
   g['slice']=slice(offset,offset+len(g['allowed']));offset+=len(g['allowed'])
   for m in g['minerals']:
    self.channels.append(m);self.endmembers[type(m).__name__]=m
  self.A=np.array([[m.params['formula'].get(e,0) for m in self.channels] for e in ELEMENTS]);self.oxygen=np.array([m.params['formula'].get('O',0) for m in self.channels]);self.masses=np.array([sum(v*atomic_masses[e] for e,v in m.params['formula'].items()) for m in self.channels]);self.source_masses=np.array([m.params['molar_mass'] for m in self.channels]);self.b=np.array([1.2,1.2*.15/.85,1.,.12,.085,.016]);self.bulkO=1.2+1.2*.15/.85+2+1.5*.12+.085+.5*.016;self.As=self.A/self.b[:,None];self.bulk_mass=float(self.masses@np.linalg.lstsq(self.A,self.b,rcond=None)[0]);self.P=None
 def inventory(self):return {'version':self.version,'groups':[{'name':g['name'],'endmembers':[type(m).__name__ for m in g['minerals']],'marginal_molar_mass_relative':[float(ms/m.params['molar_mass']-1) for m,ms in zip(g['minerals'],[sum(v*atomic_masses[e] for e,v in m.params['formula'].items()) for m in g['minerals']])]} for g in self.groups],'rejected_groups':self.rejected,'variables':len(self.channels),'elements':ELEMENTS,'bulk_atom_counts':self.b.tolist(),'bulk_O':self.bulkO,'solid_solutions_not_pure_vertex_approximation':True,'redox_scope':'FeII conditional, not completeFeIII/oxygenfugacity qualification'}
 def set_state(self,P,T):
  if not(1e9<=P<=150e9 and 300<=T<=2500):raise ValueError('FROZEN_EOS_DOMAIN')
  self.P=P;self.T=T
  for g in self.groups:
   g['phase'].set_state(P,T)
   # Trigger every necessary endmember Gibbs; a missing domain prevents this pool state.
   for m in g['minerals']:
    if not np.isfinite(m.molar_gibbs) or m.molar_volume<=0:raise ValueError('ENDMEMBER_DOMAIN_'+type(m).__name__)
 def phase_values(self,g,n,properties=False):
  amount=float(sum(n));phase=g['phase']
  if hasattr(phase,'solution_model'):
   x=np.zeros(len(phase.endmembers));x[g['allowed']]=n/amount if amount>1e-30 else np.full(len(n),1/len(n));phase.set_composition(x)
   G=phase.molar_gibbs;mu=phase.partial_gibbs[g['allowed']]
  else:G=phase.molar_gibbs;mu=np.array([G])
  if not properties:return amount*G,np.asarray(mu)
  return {f:float(getattr(phase,f)) for f in FIELDS}
 def objective(self,n):
  total=0.;grad=np.zeros(len(n))
  for g in self.groups:
   G,mu=self.phase_values(g,n[g['slice']]);total+=G;grad[g['slice']]=mu
  return total/(Rgas*self.T),grad/(Rgas*self.T)
 def start(self,seed):
  rng=np.random.default_rng(seed);c=rng.normal(size=len(self.channels));eps=np.full(len(c),1e-10);b=self.b-self.A@eps;lp=linprog(c,A_eq=self.A,b_eq=b,bounds=(0,None),method='highs',options={'threads':1,'parallel':False});
  if not lp.success:raise ValueError('BULK_NOT_FEASIBLE')
  return lp.x+eps
 def equilibrium(self,P,T,label):
  self.budget.reserve('equilibrium_states',detail={'P':P,'T':T,'version':self.version,'label':label});self.set_state(P,T);solutions=[]
  for seed in [11,47]:
   self.budget.reserve('nonlinear_solves');x0=self.start(seed);result=minimize(lambda n:self.objective(n),x0,jac=True,method='SLSQP',bounds=[(0,None)]*len(x0),constraints={'type':'eq','fun':lambda n:self.As@n-1,'jac':lambda n:self.As},options={'maxiter':300,'ftol':1e-11});solutions.append(result)
  best=min(solutions,key=lambda r:r.fun);n=np.maximum(best.x,0);value,grad=self.objective(n);active=n>1e-8;lam=np.linalg.lstsq(self.A[:,active].T,grad[active],rcond=None)[0];stationarity=float(np.max(abs(self.A[:,active].T@lam-grad[active]))) if np.any(active) else float('inf');tangents=[]
  for g in self.groups:
   Ag=self.A[:,g['slice']];nn=n[g['slice']];N=len(nn)
   if N==1:
    G,mu=self.phase_values(g,np.ones(1));minimum=G/(Rgas*T)-float(lam@Ag[:,0])
   else:
    def tangent(x):
     G,mu=self.phase_values(g,x);return G/(Rgas*T)-float(lam@(Ag@x)),mu/(Rgas*T)-Ag.T@lam
    candidates=[]
    for start in [np.full(N,1/N),nn/sum(nn) if sum(nn)>1e-10 else np.eye(N)[0]]:
     self.budget.reserve('nonlinear_solves');s=minimize(tangent,start,jac=True,method='SLSQP',bounds=[(0,1)]*N,constraints={'type':'eq','fun':lambda x:sum(x)-1,'jac':lambda x:np.ones(N)},options={'maxiter':300,'ftol':1e-12});candidates.append(s)
    minimum=float(min(s.fun for s in candidates))
   tangents.append({'phase':g['name'],'minimum_tangent_over_RT':float(minimum),'present':bool(sum(nn)>1e-8)})
  self.objective(n);properties={f:0. for f in ['molar_gibbs','molar_volume','molar_entropy','molar_enthalpy','molar_heat_capacity_p']};phase_rows=[];compress=0;alpha=0
  for g in self.groups:
   ns=n[g['slice']];amount=float(sum(ns))
   if amount<1e-10:continue
   props=self.phase_values(g,ns,True)
   for f in properties:properties[f]+=amount*props[f]
   compress+=amount*props['molar_volume']/props['isothermal_bulk_modulus_reuss'];alpha+=amount*props['molar_volume']*props['thermal_expansivity'];phase_rows.append({'phase':g['name'],'formula_amount':amount,'molar_fractions':(ns/amount).tolist(),'endmembers':[type(m).__name__ for m in g['minerals']]})
  balance=float(max(abs(self.As@n-1)));Oerror=abs(self.oxygen@n/self.bulkO-1);M=float(self.masses@n);Msource=float(self.source_masses@n);V=properties['molar_volume'];min_t=min(t['minimum_tangent_over_RT'] for t in tangents);multi=abs(solutions[0].fun-solutions[1].fun)/max(abs(value),1)
  passed=balance<=1e-10 and Oerror<=1e-10 and stationarity<=1e-6 and min_t>=-1e-6 and multi<=1e-8 and best.success
  return {'version':self.version,'P_Pa':P,'T_K':T,'status':'EQUILIBRIUM_PASS' if passed else 'EQUILIBRIUM_FAILED','optimizer_success':bool(best.success),'optimizer_messages':[str(s.message) for s in solutions],'balance_relative':balance,'oxygen_relative':float(Oerror),'stationarity_over_RT':stationarity,'minimum_tangent_over_RT':min_t,'multistart_G_relative':float(multi),'G_J_per_bulk_formula':properties['molar_gibbs'],'rho_stoichiometric_kg_m3':M/V,'rho_source_rounded_mass_kg_m3':Msource/V,'source_molar_mass_discrepancy_relative':Msource/M-1,'S_J_kg_K':properties['molar_entropy']/M,'h_J_kg':properties['molar_enthalpy']/M,'Cp_fixed_phase_J_kg_K':properties['molar_heat_capacity_p']/M,'Cp_full_reaction_equilibrium_qualified':False,'K_fixed_phase_Pa':V/compress,'alpha_fixed_phase_K_inv':alpha/V,'phase_assemblage':phase_rows,'tangent_phase_checks':tangents,'n':n.tolist(),'canonical':False,'full_T0_provider_qualified':False}
