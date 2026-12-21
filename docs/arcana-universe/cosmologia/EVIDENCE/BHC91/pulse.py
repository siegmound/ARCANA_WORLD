from wall import *
def run(tag,amp,pert,h,dtfac=.25):
 sol=kink(16,amp);assert sol.success
 z=np.linspace(-16,16,round(32/h)+1)
 x,y,a,b=profile(sol,z)
 q=np.array([x,y,0*x,0*x]);q0=q.copy()
 g=1/np.cosh(z);g[[0,-1]]=0
 q[1]+=pert*g
 q[2]+=.5*abs(pert)*g*(1+.2*np.sin(z))
 q[3]+=.25*abs(pert)*g
 p=np.zeros_like(q)
 # Fixed endpoint values at vacua, t<=10, dt divides 0.1
 n=int(round(.1/(dtfac*h)));dt=.1/n
 def acc(q):
  x,y,u,v=q;X=x*x+y*y
  f=18-66*X+48*X*X+.5*(u*u+v*v)
  r=-np.array([f*x,(1+f)*y,(2+.5*X)*u,(3+.5*X)*v])
  r[:,1:-1]+=(q[:,2:]+q[:,:-2]-2*q[:,1:-1])/h**2
  r[:,[0,-1]]=0
  return r
 def energy():
  x,y,u,v=q;X=x*x+y*y
  V=fields(x,y,8)[0]-.5+(1+.25*X)*u*u+(1.5+.25*X)*v*v
  return h*(V.sum()+.5*np.sum(p*p))+.5*np.sum(np.diff(q,axis=1)**2)/h
 a=acc(q)
 for j in range(100*n+1):
  if j%n==0:
   yield [tag,h,dt,pert,j*dt,energy(),q[1,len(z)//2],np.hypot(*q[:2]).min(),np.max(np.sqrt(np.sum((q-q0)**2,axis=0)))]
  p+=.5*dt*a;q+=dt*p;a=acc(q);p+=.5*dt*a
if __name__=='__main__':
 with open('pulse.csv','w') as f:
  wr=csv.writer(f);wr.writerow('branch h dt perturb time energy y0 minRad maxShift'.split())
  for h in (.04,.02,.01):
   for name,amp in [('broad',1),('narrow',.75)]:
    for pert in [-.05,0,.05]:
     a=list(run(name,amp,pert,h));wr.writerows(a)
     print(name,h,pert,a[-1][6:],flush=True)
