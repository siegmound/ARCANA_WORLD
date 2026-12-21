import os
for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[var]='1'
import model,spectrum,csv
from model import *
from check import independent
def scan(k,g,lam):
 model.k=spectrum.k=k
 if lam>=-.5:
  return 'excluded_outer_basin'
 s=solve(g,lam,np.sqrt((-lam-.5)/1.5),1e-7)
 if not s.success:return 'not_converged'
 if s.p[0]<-6 or s.y[0,0]<.1:return 'degenerate'
 sol=solve(g,lam,tol=2e-8,init=s)
 if not sol.success:return 'not_refined'
 L=4*np.exp(sol.p[0]);h=sol.p[1]
 x,y,v,w,A,B=profile(sol,4096);U=fields(x,y,g)[0];V=U+lam
 m=lambda z:np.mean(z)*L
 C=m(np.exp(2*A));pot=m(np.exp(4*A)*V);grad=m(np.exp(4*A)*(.5*(v*v+w*w)-6/k*B*B))
 ham=max(abs(B*B-h*np.exp(-2*A)-k/6*(.5*(v*v+w*w)-V)))
 rule=abs(k/3*m(v*v+w*w)+h*m(np.exp(-2*A)))
 vir=abs(pot+3*grad)
 radius=np.hypot(x,y)
 wind=np.unwrap(np.angle(np.r_[x+1j*y,x[0]+1j*y[0]]))[-1]/(2*np.pi)
 assert abs(wind-1)<1e-7 and min(radius)**2>(1+g)/(3*g)
 assert max(ham,rule,vir,abs(3*h*C/k-pot-grad))<1e-5
 pref=f'g{g}_k{k}_l{abs(lam)}'
 np.savetxt(pref+'_background.csv',np.c_[L*np.arange(4096)/4096,x,y,v,w,A,B,U][::8],delimiter=',',header='chi,x,y,dx,dy,A,dA,U',comments='')
 prev=None
 for n in [65,129,193]:
  b,res,rr,t,p,a,mode=spectrum.spec(sol,g,lam,n)
  diff=max(abs(prev-b)) if prev is not None else ''
  prev=b
  eig.writerow([g,k,lam,n,*b,*t,*p,*a,max(res),max(rr),diff])
 assert b[0]>0 and abs(t[0])<1e-7 and t[1]>0 and p[0]>0 and a[0]>0
 assert max(rr)<1e-5 and max(res)<1e-5 and diff<1e-5
 weight=abs(np.mean(mode[:n,0]))/np.sqrt(np.mean(mode[:n,0]**2))
 assert weight>.3
 check=independent(sol,g,lam,k,b[0],mode)
 assert abs(check-b[0])<1e-5
 np.savetxt(pref+'_mode.csv',np.c_[np.arange(n)*L/n,mode[:,0].reshape(3,n).T/mode[0,0]],delimiter=',',header='chi,psi,dx,dy',comments='')
 tab.writerow([g,k,lam,L,h,max(A)-min(A),min(radius),wind,C,pot,grad,ham,rule,vir,-6*h,b[0],check,weight,t[1],p[0],a[0],np.sqrt(t[1]/-h)])
 return 'linear_candidate'
with open('search.csv','w') as f,open('backgrounds.csv','w') as r,open('spectra.csv','w') as e:
 log=csv.writer(f);log.writerow(['gamma','k','lambda','status'])
 tab=csv.writer(r);tab.writerow('g k lam L h warp minRadius winding C P B constraint sumRule virial frozenM2 m2 independent overlap tensor1 phi0 a0 hierarchy'.split())
 eig=csv.writer(e);eig.writerow(['g','k','lam','N']+[s+str(i) for s in ['mixed','tensor','phi','a'] for i in range(6 if s=='mixed' else 5)]+['fullResidual','normalResidual','deltaMixed'])
 for k in (12,1,.1,.01,.001):
  for g in ([1,8] if k==12 else [8]):
   for lam in [0,-.5,-1,-1.5,-2,-2.5,-3,-4]:
    result=scan(k,g,lam)
    log.writerow([g,k,lam,result]);f.flush();r.flush();e.flush()
