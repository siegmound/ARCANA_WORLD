"""Phase/composition/domain-bound volumetric alloy EOS, never a full core provider."""
from common import *
import numpy as np
from scipy.optimize import brentq
ADD=json.loads((CODE/'provider_addendum.json').read_text());THERM=json.loads((CODE/'liquid_thermal_addendum.json').read_text());NA=6.02214076e23;M={'Fe':.055845,'Ni':.0586934,'Si':.0280855,'S':.032065}
class AlloyDomainError(ValueError):pass
def pressure_ratio(x,K,kp,kind):
 if kind=='Vinet':
  eta=x**(1/3);return 3*K*(1-eta)/eta**2*np.exp(1.5*(kp-1)*(1-eta))
 return 1.5*K*(x**(-7/3)-x**(-5/3))*(1+.75*(kp-4)*(x**(-2/3)-1))
class Alloy:
 def __init__(self,record,solid=True):self.record=record;self.solid=solid
 def state(self,P,T,X=None):
  d=self.record
  if X is not None and X!=d['atomic_fractions']:raise AlloyDomainError('COMPOSITION_NOT_CALIBRATED')
  if self.solid:
   lo,hi=np.array(d['pressure_GPa'])*1e9
   if T!=300 or not lo<=P<=hi:raise AlloyDomainError('SOLID_CALIBRATION_DOMAIN')
   rho0=2*sum(M[e]*x for e,x in d['atomic_fractions'].items())/(NA*d['V0_A3_two_atoms']*1e-30);K=d['K0_GPa']*1e9;kind='Vinet'
  else:
   if not 2e9<=P<=10e9 or T!=2000:raise AlloyDomainError('LIQUID_FROZEN_DIAGNOSTIC_DOMAIN')
   ratio=np.exp(-d['alpha_K_inv']*(T-d['T0_K']));rho0=d['rho0_g_cm3']*1000*ratio;K=d['K0_GPa']*1e9*ratio**THERM['deltaT_BM3'][d['id']];kind='BM3'
  kp=d['Kprime'];x=brentq(lambda x:pressure_ratio(x,K,kp,kind)-P,.2,1.01,xtol=1e-14,rtol=1e-13);bulk=-x*np.imag(pressure_ratio(x+1e-20j,K,kp,kind))/1e-20;res=abs(pressure_ratio(x,K,kp,kind)-P)/max(K,P);assert bulk>0 and res<=1e-10
  return {'rho_kg_m3':rho0/x,'K_T_Pa':float(bulk),'relative_inverse_residual':res,'V_V0':x,'phase':d['phase'],'composition_basis':'atomic','G_J_mol':None,'S_J_mol_K':None,'h_J_kg':None,'Cp_J_kg_K':None,'full_core_provider':False}
if __name__=='__main__':
 bounded();budget=Budget('A',CON['A']['budgets']);rows=[];negatives=[]
 for d in ADD['alloy_solid']+ADD['alloy_liquid']:
  solid=d in ADD['alloy_solid'];model=Alloy(d,solid);pressures=np.linspace(*np.array(d['pressure_GPa'])*1e9,5) if solid else np.array(d['evaluation_P_GPa'])*1e9;T=300 if solid else 2000
  for P in pressures:
   budget.reserve('qualification_states');v=model.state(float(P),T);rows.append({'id':d['id'],'P_Pa':float(P),'T_K':T,**v})
  for P,t,X in [(365e9,5000,None),(float(pressures[0]),T,{'Fe':.95,'Ni':.05})]:
   try:model.state(P,t,X);raise AssertionError('INVALID_ALLOY_ADMITTED')
   except AlloyDomainError as e:negatives.append({'id':d['id'],'P':P,'T':t,'reason':str(e),'rejected':True})
 write(ROOTS['A']/'ALLOY_EOS_QUALIFICATION.json',{'states':rows,'negative_tests':negatives,'all_inverse_states_pass':True,'solid_X_calibrations':'Fe0.91Ni0.09 andFe0.8Ni0.1Si0.1, atomicfractions','REFERENCE_METAL_CONTROL_Fe95Ni5_weight_fraction_qualified':False,'hot_fullpressure_core_qualified':False,'solid_liquid_Gibbs_equilibrium_qualified':False,'caloric_properties_qualified':False,'new_radial_calls':0,'source_numerical_data_and_formulations_acquired':True,'source_license':'CCBY4MorrisonSI numericreference plus factualTerasakiTable4transcription; fullunknownrights papersprivate','no_density_fit_or_domain_extension':True})
 print('ALLOY_VOLUMETRIC_DIAGNOSTICS_PASS_FULL_CORE_BLOCKED',len(rows),len(negatives))
