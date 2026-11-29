"""Isolated static candidate hydrostatics. SI throughout; no time/history API."""
import json,time,math,csv
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import least_squares,brentq
from numpy.polynomial.legendre import leggauss
from provider import Provider,DomainError,ROOT,CON
G=6.67430e-11;R=6371000.;GS=9.82;MT=GS*R**2/G;PSCALE=1e11
class Budget:
 def __init__(self,path):
  self.path=path;self.state={'cases':0,'ODE_integrations':0,'rhs':0,'events':[]};assert not path.exists()
  if path.parent.name.startswith('radial_'):
   for prior in ROOT.glob('radial_*/BUDGET.json'):
    d=json.loads(prior.read_text())
    for k in ['cases','ODE_integrations','rhs']:self.state[k]=max(self.state[k],d[k])
   self.state['prior_totals_carried']=dict((k,self.state[k]) for k in ['cases','ODE_integrations','rhs'])
 def reserve(self,kind,detail=None):
  caps={'cases':64,'ODE_integrations':1024,'rhs':2000000}
  if self.state[kind]>=caps[kind]:raise RuntimeError('BUDGET_EXHAUSTED_'+kind)
  self.state[kind]+=1
  if kind!='rhs':
   self.state['events'].append({'kind':kind,'detail':detail,'unix_s':time.time()});self.flush()
 def flush(self):self.path.write_text(json.dumps(self.state,indent=2))
class Planet:
 def __init__(self,provider,budget,rtol=1e-8,Psurface=0.,center=100.):
  self.eos=provider;self.budget=budget;self.rtol=rtol;self.ps=Psurface;self.center=center;self.trials=[];self.last=None
 def segment(self,group,p0,p1,y):
  self.budget.reserve('ODE_integrations',{'group':group,'P0':p0,'P1':p1,'rtol':self.rtol})
  def rhs(x,y):
   self.budget.reserve('rhs');u,v=y
   if min(u,v)<=0:raise DomainError('NONPOSITIVE_RADIAL_STATE')
   rho=self.eos.state(x*PSCALE,group)['rho'];du=-2*PSCALE/(G*v*rho*R**2);dv=(4*np.pi*rho-3*v)/(2*u)*du
   return [du,dv]
  s=solve_ivp(rhs,(p0/PSCALE,p1/PSCALE),y,method='DOP853',rtol=self.rtol,atol=[1e-14,1e-8],dense_output=True,max_step=.05)
  if not s.success:raise RuntimeError('ODE_FAILED '+s.message)
  return s
 def integrate(self,parameters):
  pc,pi=np.array(parameters)*PSCALE
  if not(200e9<=pc<=365e9 and 20e9<=pi<=150e9 and pi<pc):raise DomainError('SHOOT_DOMAIN')
  state=self.eos.state(pc,'core');rho=state['rho'];K=state['K_Pa'];r0=self.center;A=2*np.pi*G*rho*rho/3;p0=pc-A*r0*r0;v0=4*np.pi*rho/3-4*np.pi*rho*A*r0*r0/(5*K)
  c=self.segment('core',p0,pi,[r0*r0/R**2,v0]);m=self.segment('mantle',pi,self.ps,c.y[:,-1]);u,v=m.y[:,-1];radius=np.sqrt(u)*R;mass=v*radius**3;rc=np.sqrt(c.y[0,-1])*R
  self.last={'core':c,'mantle':m,'Pc':pc,'Pi':pi,'Rc':rc,'rho_c':rho,'r0':r0,'v0':v0,'radius':radius,'mass':mass,'g':G*mass/radius**2}
  residual=[radius/R-1,mass/MT-1];row={'Pc_Pa':pc,'P_CMB_Pa':pi,'Rc_m':rc,'R_m':radius,'mass_kg':mass,'g_m_s2':self.last['g'],'residual':residual};self.trials.append(row);return residual
 def close(self,start=(3.4,1.3)):
  if not getattr(self.eos,'volume_root_qualified',True):raise DomainError('V1_VOLUME_ROOT_GATE_FAILED_REQUIRES_QUALIFIED_V2_TABLES')
  solution=least_squares(self.integrate,start,bounds=([2.,.2],[3.65,1.5]),xtol=1e-11,ftol=1e-11,gtol=1e-11,diff_step=1e-4,max_nfev=80)
  residual=self.integrate(solution.x);d=self.last
  passed=max(abs(np.array(residual)))<=1e-6 and abs(d['g']/GS-1)<=1e-6 and 2e6<=d['Rc']<=4.8e6
  return {'status':'NUMERICAL_CLOSURE_PASS' if passed else 'CLOSURE_FAILED','parameters':solution.x.tolist(),'solver_success':bool(solution.success),'nfev':solution.nfev,'residual':residual,'Pc_Pa':d['Pc'],'P_CMB_Pa':d['Pi'],'Rc_m':d['Rc'],'R_m':d['radius'],'mass_kg':d['mass'],'g_m_s2':d['g'],'core_mass_fraction':(d['core'].y[1,-1]*d['Rc']**3)/d['mass'],'rho_c':d['rho_c'],'canonical':False,'full_T0_admitted':False}
 def independent(self,order=12):
  d=self.last;nodes,weights=leggauss(order);mass=4*np.pi*d['rho_c']*d['r0']**3/3;pressure=d['Pc']-d['core'].t[0]*PSCALE;phase_jumps=0
  for group in ['core','mantle']:
   sol=d[group]
   for a,b in zip(sol.t[:-1],sol.t[1:]):
    rlo=np.sqrt(sol.sol(a)[0])*R;rhi=np.sqrt(sol.sol(b)[0])*R
    for x,w in zip(nodes,weights):
     r=(rlo+rhi)/2+x*(rhi-rlo)/2;p=brentq(lambda p:np.sqrt(sol.sol(p)[0])*R-r,b,a,xtol=1e-14,rtol=1e-14);u,v=sol.sol(p);rho=self.eos.state(p*PSCALE,group)['rho'];factor=w*(rhi-rlo)/2
     mass+=factor*4*np.pi*r*r*rho;pressure+=factor*rho*G*v*r
  return {'quadrature_order':order,'mass_relative':abs(mass/d['mass']-1),'hydrostatic_relative':abs(pressure/(d['Pc']-self.ps)-1),'interface_pressure_relative':0.,'mass_kg_independent':mass,'central_pressure_difference_Pa':pressure}
 def profile(self,path):
  d=self.last
  with path.open('x') as f:
   fields=['group','r_m','m_kg','g_m_s2','P_Pa','T_K','rho','K_Pa','cp_J_kg_K','alpha_K_inv','h_J_kg','s_J_kg_K','G_J_kg','phase'];writer=csv.DictWriter(f,fields);writer.writeheader()
   writer.writerow({'group':'core','r_m':0.,'m_kg':0.,'g_m_s2':0.,'P_Pa':d['Pc'],'T_K':self.eos.T,**{k:v for k,v in self.eos.state(d['Pc'],'core').items() if k!='weights'}})
   for group in ['core','mantle']:
    s=d[group]
    for p in np.linspace(s.t[0],s.t[-1],501):
     u,v=s.sol(p);r=np.sqrt(u)*R;st=self.eos.state(p*PSCALE,group);writer.writerow({'group':group,'r_m':r,'m_kg':v*r**3,'g_m_s2':G*v*r,'P_Pa':p*PSCALE,'T_K':self.eos.T,**{k:v for k,v in st.items() if k!='weights'}})
