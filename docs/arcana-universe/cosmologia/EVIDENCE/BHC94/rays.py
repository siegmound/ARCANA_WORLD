from core import *
from scipy.interpolate import RectBivariateSpline
from scipy.integrate import solve_ivp
def trace(job,end=1.2):
 n,ext,e=job
 h,r,*_=grid(n,e);r=r[r[:,0]<.45,0]
 step=.025 if ext==2 else .05
 path=root/f'axis_{n}_{ext}_{int(10*e)}.npz'
 if '--raw' in sys.argv:
  states=frames(*job)
  block=np.array([s[:len(r),0,:7] for s in states[:round(1.2/step)+1]])
  np.savez_compressed(path,metric=block)
 v=np.load(path)['metric'][:round(end/step)+1];times=np.arange(len(v))*step
 assert times[-1]>=end-1e-10
 spl=[RectBivariateSpline(times,np.r_[-r[::-1],r],np.hstack([(-1 if i==1 else 1)*v[:,::-1,i],v[:,:,i]]),kx=5,ky=5) for i in [0,1,3,6]]
 def rhs(t,Y):
  x,logk,lam=Y
  T,b,g=[q.ev(t,x) for q in spl[:3]]
  dt,db,dg=[q.ev(t,x,dx=1) for q in spl[:3]]
  rt,rb,rg=[q.ev(t,x,dy=1) for q in spl[:3]]
  disc=b*b-T*g;w=(-b-np.sqrt(disc))/g
  # Gamma^t_{ab} (1,w)^a (1,w)^b
  Ct=dt*.5+rt*w+(rb-dg*.5)*w*w
  Cr=db-rt*.5+dg*w+rg*.5*w*w
  return [w,(g*Ct-b*Cr)/disc,np.exp(-logk)]
 def crossing(t,Y):return Y[0]
 rows=[];paths=[]
 for x0 in [.02,.04,.06,.07,.075,.08,.10,.12,.15,.20]:
  sol=solve_ivp(rhs,[0,end],[x0,0,0],method='DOP853',max_step=.025,rtol=1e-10,atol=1e-12,dense_output=True,events=crossing)
  assert sol.success and len(sol.t_events[0])<=1
  t=np.linspace(0,end,round(end*200)+1)
  x,lk,lam=sol.sol(t);assert max(abs(x))<r[-1]
  R=x*np.sqrt(spl[3].ev(t,x));kt=np.exp(lk)
  T,b,g=[q.ev(t,x) for q in spl[:3]]
  alpha=np.sqrt(b*b/g-T);E=kt*alpha
  paths.extend(np.c_[np.full(len(t),x0),t,x,lam,R,E])
  event=[np.nan]*5
  if len(sol.t_events[0]):
   tc=sol.t_events[0][0];Y=sol.sol(tc);A=spl[3].ev(tc,0)
   slope=rhs(tc,Y)[0]*np.sqrt(A)*np.exp(Y[1])
   event=[tc,Y[2],np.exp(Y[1]),slope,spl[2].ev(tc,0)/A-1]
  rows.append([n,ext,e,x0,*event,*sol.sol(.95),max(abs(x[t<=.95]))])
 return rows,paths
if __name__=='__main__':
 rows=[]
 for job in jobs+[(192,2,.6),(320,0,.2)]:
  a,p=trace(job);rows.extend(a)
  if job==(320,0,.6):np.savetxt('paths.csv',p,delimiter=',',comments='',header='r0,t,r,lambda,R,E')
 np.savetxt('short.csv',trace((320,0,.6),1.05)[0],delimiter=',',comments='',header='N,ext,eps,r0,tc,lc,kt,slope,iso,r95,logkt95,l95,rmax95')
 np.savetxt('rays.csv',rows,delimiter=',',comments='',header='N,ext,eps,r0,tc,lc,kt,slope,iso,r95,logkt95,l95,rmax95')
