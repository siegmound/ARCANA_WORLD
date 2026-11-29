import json,math
from pathlib import Path
import numpy as np
import pytest
from radial import Planet,Budget,G,R,ROOT,Provider,DomainError
from checks import inputs,conservation,GateError
class Constant:
 T=300
 def __init__(self,c,m):self.c=c;self.m=m
 def state(self,P,group):return {'rho':self.c if group=='core' else self.m,'K_Pa':1e99}
@pytest.mark.parametrize('c,m,rc',[(6500.,6500.,4.1e6),(10000.,4500.,3.5e6)])
def test_analytic_radial(c,m,rc,tmp_path):
 pi=4*np.pi*G*m/3*(m*(R*R-rc*rc)/2+(c-m)*rc**3*(1/rc-1/R));pc=pi+2*np.pi*G*c*c*rc*rc/3
 p=Planet(Constant(c,m),Budget(tmp_path/'budget.json'),1e-9);p.integrate([pc/1e11,pi/1e11]);d=p.last;mass=4*np.pi/3*(c*rc**3+m*(R**3-rc**3))
 assert abs(d['Rc']/rc-1)<1e-6 and abs(d['radius']/R-1)<1e-6 and abs(d['mass']/mass-1)<1e-6
 assert abs(d['g']/(G*mass/R**2)-1)<1e-6
 q=p.independent();p.budget.flush();assert q['mass_relative']<1e-6 and q['hydrostatic_relative']<1e-5
@pytest.mark.parametrize('mutation',['units','source','layers','elements','mass','K','interface','EOS','budget'])
def test_reject(mutation,tmp_path):
 f=tmp_path/'source';f.write_text('pinned');from acquire import sha
 u={'P':'Pa','rho':'kg/m^3','T':'K','r':'m'};s=f;pin=sha(f);layers=[0,1,2];reservoir=[.3,.7]
 if mutation=='units':u['P']='GPa'
 if mutation=='source':f.write_text('corrupted')
 if mutation=='layers':layers=[0,2,1]
 if mutation=='elements':reservoir=[.3,.71]
 with pytest.raises((GateError,DomainError,RuntimeError)):
  inputs(u,s,pin,layers,1.,reservoir)
  conservation(1.01 if mutation=='mass' else 1.,1.,-1. if mutation=='K' else 1.,1. if mutation=='interface' else 0.,1.)
  if mutation=='EOS':Provider.load(1000).state(150e9+1,'mantle')
  if mutation=='budget':
   b=Budget(tmp_path/'b.json');b.state['ODE_integrations']=1024;b.reserve('ODE_integrations')
def test_frozen_eos_gate():
 d=json.loads((ROOT/'qualification_attempt03/RESULT.json').read_text());assert d['status']=='PASS';assert len(d['tests'])==54
def test_independent_eos_and_bounded_derivatives():
 for filename in ['INDEPENDENT_EOS.json','BOUNDARY_SAFE_DERIVATIVES.json','GIBBS_HOLDOUTS.json']:
  d=json.loads((ROOT/filename).read_text());assert d['status']=='PASS';assert d['qualification_points_upper_bound_including_prior']<=4096
 d=json.loads((ROOT/'BOUNDARY_SAFE_DERIVATIVES.json').read_text())
 assert all(300<=t<=1500 for c in d['checks'] for t in c['external_probe_T'])
def test_geochemical_units_and_closed_stocks():
 d=json.loads((ROOT/'COMPOSITION_ALTERNATIVES.json').read_text());assert d['source_blob_verified']=='a729a14b13c97d3c26607a9b173ce6357e8f25b3'
 assert abs(d['Earth_controls']['Pyrolite']['Mg_Si']-1.2545907661562876)<1e-12
 assert len(d['candidate_stock_scenarios'])==9
 for row in d['candidate_stock_scenarios']:
  assert row['element_reservoir_closure_error']<=1e-10 and not row['canonical'] and not row['alloy_EOS_qualified']
def test_g48_symbolic_is_not_native_qualification():
 d=json.loads((ROOT.parent/'R6_G48_AMR_DESIGN_20261129_NEW01/SYMBOLIC_IDENTITIES.json').read_text());assert d['analytic_design_identities_pass'];assert not d['native_geometry_qualification'] and not d['inf_sup_qualification'] and d['native_calls']==0

@pytest.mark.parametrize("variant",["MgSi","Fe"])
def test_loaded_tables_keep_composition_domain(variant):
 with pytest.raises(DomainError):
  if variant=="MgSi":Provider.load(1000,2.)
  else:
   from fe_provider import FeProvider
   FeProvider.load(.4)

def test_strict_volume_root_gate_preserves_v1_diagnostics(tmp_path):
 report=json.loads((ROOT/'SLB_PRECISION_V2_QUALIFICATION.json').read_text())
 assert report['status']=='PASS' and report['qualification_points_total_upper_bound']<=4096
 assert report['max_v2_inverse_residual_relative']<=1e-10 and report['max_v1_inverse_residual_relative']>1e-10
 p=Planet(Provider.load(1000),Budget(tmp_path/'strict.json'))
 with pytest.raises(DomainError,match='V1_VOLUME_ROOT_GATE_FAILED'):p.close()
 assert p.budget.state['ODE_integrations']==0 and p.budget.state['rhs']==0
