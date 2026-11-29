"""Apply identical KKT refinement to both seeds before the frozen multistart gate."""
from common import *
bounded()
import numpy as np
from scipy.optimize import minimize
from thermo_provider import Pool,Rgas
budget=Budget('A',CON['A']['budgets']);pool=Pool('SLB_2024',budget);root=ROOTS['A'];budget.reserve('equilibrium_states',detail='SLB2024identicalpolish_multistart');pool.set_state(25e9,2000.);previous=json.loads((root/'equilibrium_conditioned02/SLB_2024.json').read_text());nref=np.array(previous['n']);offset=np.linalg.lstsq(pool.A.T,pool.objective(nref)[1],rcond=None)[0]
def objective(n):
 g,mu=pool.objective(n);return g-offset@(pool.A@n),mu-pool.A.T@offset
states=[]
for initial in [nref,pool.start(81)]:
 budget.reserve('nonlinear_solves');s=minimize(objective,initial,jac=True,method='SLSQP',bounds=[(0,None)]*len(initial),constraints={'type':'eq','fun':lambda n:pool.As@n-1,'jac':lambda n:pool.As},options={'maxiter':300,'ftol':1e-12});n=np.maximum(s.x,0);active=np.flatnonzero(n>1e-8);n[np.setdiff1d(np.arange(len(n)),active)]=0;lam=np.linalg.lstsq(pool.A[:,active].T,pool.objective(n)[1][active],rcond=None)[0];budget.reserve('nonlinear_solves');residuals=[]
 for _ in range(60):
  value,grad=pool.objective(n);station=grad[active]-pool.A[:,active].T@lam;balance=pool.As@n-1;err=max(max(abs(station)),max(abs(balance)));residuals.append(float(err))
  if err<1e-9:break
  H=np.zeros((len(n),len(n)))
  for g in pool.groups:
   sl=g['slice'];amount=sum(n[sl]);phase=g['phase']
   if amount>1e-12 and hasattr(phase,'solution_model'):pool.phase_values(g,n[sl]);H[sl,sl]=phase.gibbs_hessian[np.ix_(g['allowed'],g['allowed'])]/(amount*Rgas*2000.)
  Aa=pool.A[:,active];As=pool.As[:,active];K=np.block([[H[np.ix_(active,active)],-Aa.T],[As,np.zeros((6,6))]]);step=np.linalg.lstsq(K,-np.r_[station,balance],rcond=1e-13)[0];dn=step[:len(active)];alpha=min(1.,.95*min((-n[active][dn<0]/dn[dn<0]),default=1e99));ok=False
  for _ in range(25):
   trial=n.copy();trial[active]+=alpha*dn;lt=lam+alpha*step[len(active):];gt=pool.objective(trial)[1];et=max(max(abs(pool.As@trial-1)),max(abs(gt[active]-Aa.T@lt)))
   if et<err:n=trial;lam=lt;ok=True;break
   alpha*=.5
  if not ok:break
 value,grad=pool.objective(n);states.append({'n':n.tolist(),'G_over_RT':float(value),'stationarity_over_RT':float(max(abs(grad[active]-pool.A[:,active].T@lam))),'balance_relative':float(max(abs(pool.As@n-1))),'oxygen_relative':float(abs(pool.oxygen@n/pool.bulkO-1)),'lambda':lam.tolist(),'newton_residuals':residuals})
spread=abs(states[0]['G_over_RT']-states[1]['G_over_RT'])/max(abs(states[0]['G_over_RT']),1);best=min(states,key=lambda d:d['G_over_RT']);n=np.array(best['n']);lam=np.array(best['lambda']);tangents=[]
for g in pool.groups:
 Ag=pool.A[:,g['slice']];N=len(g['allowed']);nn=n[g['slice']]
 if N==1:minimum=pool.phase_values(g,np.ones(1))[0]/(Rgas*2000)-lam@Ag[:,0]
 else:
  def fun(x):
   f,mu=pool.phase_values(g,x);return f/(Rgas*2000)-lam@(Ag@x),mu/(Rgas*2000)-Ag.T@lam
  values=[]
  for x in [np.full(N,1/N),nn/sum(nn) if sum(nn)>1e-10 else np.eye(N)[0]]:
   budget.reserve('nonlinear_solves');r=minimize(fun,x,jac=True,method='SLSQP',bounds=[(0,1)]*N,constraints={'type':'eq','fun':lambda x:sum(x)-1,'jac':lambda x:np.ones(N)},options={'maxiter':300,'ftol':1e-12});values.append(r.fun)
  minimum=min(values)
 tangents.append({'phase':g['name'],'minimum_tangent_over_RT':float(minimum)})
minimum=min(x['minimum_tangent_over_RT'] for x in tangents);passed=all(d['stationarity_over_RT']<=1e-6 and d['balance_relative']<=1e-10 and d['oxygen_relative']<=1e-10 for d in states) and spread<=1e-8 and minimum>=-1e-6
result={'status':'REFERENCE_POINT_PASS' if passed else 'REFERENCE_POINT_FAILED','version':'SLB_2024','P_Pa':25e9,'T_K':2000.,'states':states,'n_best':best['n'],'multistart_G_relative':spread,'minimum_tangent_over_RT':minimum,'tangent_checks':tangents,'full_T0_provider_qualified':False,'previous_failure_preserved':True,'budget':budget.used}
write(root/'POLISHED_MULTISTART_REFERENCE.json',result);print(result['status'],spread,minimum,[s['stationarity_over_RT'] for s in states])
