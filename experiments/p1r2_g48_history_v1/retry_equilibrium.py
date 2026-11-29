"""Conserved-energy conditioning and active KKT polish; original gates unchanged."""
from common import *
bounded()
import numpy as np,time,traceback
from scipy.optimize import minimize
from thermo_provider import Pool,ADD,Rgas
root=ROOTS['A'];out=root/'equilibrium_conditioned02';out.mkdir(exist_ok=False);budget=Budget('A',CON['A']['budgets']);rows=[]
for version in ['SLB_2011','SLB_2024']:
 row={'version':version,'P_Pa':25e9,'T_K':2000.,'status':'FAILED'};pool=Pool(version,budget)
 try:
  budget.reserve('equilibrium_states');pool.set_state(25e9,2000.);old=json.loads((root/'equilibrium_attempt01'/(version+'_P25_T2000.json')).read_text());seed=np.array(old['n']);_,mu0=pool.objective(seed);offset=np.linalg.lstsq(pool.A.T,mu0,rcond=None)[0]
  def obj(n):
   f,g=pool.objective(n);return f-offset@(pool.A@n),g-pool.A.T@offset
  candidates=[]
  for start in [seed,pool.start(81)]:
   budget.reserve('nonlinear_solves');s=minimize(obj,start,jac=True,method='SLSQP',bounds=[(0,None)]*len(start),constraints={'type':'eq','fun':lambda n:pool.As@n-1,'jac':lambda n:pool.As},options={'maxiter':300,'ftol':1e-12});candidates.append(s)
  best=min(candidates,key=lambda r:r.fun);n=np.maximum(best.x,0);before=n.copy();active=np.flatnonzero(n>1e-8);n[np.setdiff1d(np.arange(len(n)),active)]=0;lam=np.linalg.lstsq(pool.A[:,active].T,pool.objective(n)[1][active],rcond=None)[0];budget.reserve('nonlinear_solves');newton=[]
  for iteration in range(60):
   value,grad=pool.objective(n);balance=pool.As@n-1;station=grad[active]-pool.A[:,active].T@lam;error=max(np.max(abs(balance)),np.max(abs(station)));newton.append(float(error))
   if error<1e-9:break
   H=np.zeros((len(n),len(n)))
   for g in pool.groups:
    sl=g['slice'];amount=sum(n[sl]);phase=g['phase']
    if amount>1e-12 and hasattr(phase,'solution_model'):
     pool.phase_values(g,n[sl]);H[sl,sl]=phase.gibbs_hessian[np.ix_(g['allowed'],g['allowed'])]/(amount*Rgas*pool.T)
   Aa=pool.A[:,active];As=pool.As[:,active];K=np.block([[H[np.ix_(active,active)],-Aa.T],[As,np.zeros((6,6))]]);step=np.linalg.lstsq(K,-np.r_[station,balance],rcond=1e-13)[0];dn=step[:len(active)];alpha=min(1.,.95*min((-n[active][dn<0]/dn[dn<0]),default=1e99));accepted=False
   for _ in range(25):
    trial=n.copy();trial[active]+=alpha*dn;ltrial=lam+alpha*step[len(active):];gt=pool.objective(trial)[1];et=max(np.max(abs(pool.As@trial-1)),np.max(abs(gt[active]-Aa.T@ltrial)))
    if et<error:n=trial;lam=ltrial;accepted=True;break
    alpha*=.5
   if not accepted:break
  # Original, unshifted Gibbs chemical potentials and independent phase-appearance tests.
  value,grad=pool.objective(n);lam=np.linalg.lstsq(pool.A[:,active].T,grad[active],rcond=None)[0];station=float(np.max(abs(grad[active]-pool.A[:,active].T@lam)));tangents=[]
  for g in pool.groups:
   Ag=pool.A[:,g['slice']];N=len(g['allowed']);nn=n[g['slice']]
   if N==1:minimum=pool.phase_values(g,np.ones(1))[0]/(Rgas*pool.T)-float(lam@Ag[:,0])
   else:
    def fun(x):
     f,mu=pool.phase_values(g,x);return f/(Rgas*pool.T)-lam@(Ag@x),mu/(Rgas*pool.T)-Ag.T@lam
    results=[]
    for start in [np.full(N,1/N),nn/sum(nn) if sum(nn)>1e-10 else np.eye(N)[0]]:
     budget.reserve('nonlinear_solves');r=minimize(fun,start,jac=True,method='SLSQP',bounds=[(0,1)]*N,constraints={'type':'eq','fun':lambda x:sum(x)-1,'jac':lambda x:np.ones(N)},options={'maxiter':300,'ftol':1e-12});results.append(r.fun)
    minimum=min(results)
   tangents.append({'phase':g['name'],'minimum_tangent_over_RT':float(minimum)})
  balance=float(np.max(abs(pool.As@n-1)));ot=abs(pool.oxygen@n/pool.bulkO-1);ming=min(t['minimum_tangent_over_RT'] for t in tangents);rawG=[pool.objective(s.x)[0] for s in candidates];spread=abs(rawG[0]-rawG[1])/max(abs(value),1);pool.objective(n);phases=[];V=0.;S=0.;H=0.
  for g in pool.groups:
   nn=n[g['slice']];amount=float(sum(nn))
   if amount<1e-10:continue
   props=pool.phase_values(g,nn,True);V+=amount*props['molar_volume'];S+=amount*props['molar_entropy'];H+=amount*props['molar_enthalpy'];phases.append({'phase':g['name'],'n':nn.tolist(),'amount':amount,'endmembers':[type(m).__name__ for m in g['minerals']]})
  mass=float(pool.masses@n);passed=balance<=1e-10 and ot<=1e-10 and station<=1e-6 and ming>=-1e-6 and spread<=1e-8
  row.update(status='EQUILIBRIUM_PASS' if passed else 'EQUILIBRIUM_FAILED',balance_relative=balance,oxygen_relative=float(ot),stationarity_over_RT=station,minimum_tangent_over_RT=float(ming),multistart_G_relative=float(spread),raw_G_J_bulk_formula=float(value*Rgas*pool.T),rho_kg_m3=mass/V,S_J_kg_K=S/mass,h_J_kg=H/mass,n=n.tolist(),phases=phases,tangent_checks=tangents,newton_residuals=newton,optimizer_messages=[str(s.message) for s in candidates],formation_reference_subtraction_constant_on_feasible_inventory=True,full_T0_admitted=False)
 except Exception as e:row.update(error=repr(e),traceback=traceback.format_exc())
 rows.append(row);write(out/(version+'.json'),row);print(version,row['status'],row.get('stationarity_over_RT'),row.get('minimum_tangent_over_RT'),row.get('error'),flush=True)
write(root/'CONDITIONED_EQUILIBRIUM_RESULT.json',{'states':rows,'budget_used':budget.used,'radial_gate_open':False,'tolerances_unchanged':True})
