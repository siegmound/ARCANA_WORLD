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
 q=p.independent();assert q['mass_relative']<1e-6 and q['hydrostatic_relative']<1e-5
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
