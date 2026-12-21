from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp,cumulative_simpson
from scipy.interpolate import CubicSpline
from functools import lru_cache
import background as bg
@lru_cache(None)
def base(k,n):
 bg.k=k
 sol=bg.solve(8,-2,1.,2e-8)
 assert sol.success
 h=sol.p[1];L=4*np.exp(sol.p[0])
 N=8192
 x,y,v,w,A,B=bg.profile(sol,N)
 mat=np.array([A,x,y]);m=np.column_stack((mat,mat[:,0]))
 U=cumulative_simpson(np.exp(-m[0]),dx=L/N,initial=0)
 A,x,y=CubicSpline(U,m,axis=1,bc_type='periodic')(U[-1]*np.arange(n)/n)
 return h,L,U[-1],A,x,y

def evolve(k,rh,n,b,p,amp,target=.1,save=None,shift=0.,speed=1.,fine=1.):
 h,L,period,A,x,y=base(k,n)
 p=p/rh;mu=rh*(1-h*rh**2);r0=.8*rh
 freq=2j*np.pi*np.fft.fftfreq(n,period/n)
 def D(q):return np.fft.ifft(freq*np.fft.fft(q)).real
 def pot(Q):
  x,y,a,c=Q
  U,X,Y,*_=bg.fields(x,y,8)
  m=.5*(x*x+y*y);s=.5*(a*a+c*c)
  return U-2+(1+.5*m)*a*a+(1.5+.5*m)*c*c,np.array([X+s*x,Y+s*y,(2+m)*a,(3+m)*c])
 def rhs(t,u,diag=False):
  P,T=u.reshape(2,7,n)
  s,B,C=P[:3];Q=P[3:];st,bt,ct=T[:3];qt=T[3:]
  modes=np.fft.fft(P)
  Z=np.fft.ifft(freq*modes).real;ZZ=np.fft.ifft(freq**2*modes).real
  su,bu,cu=Z[:3];qu=Z[3:]
  gt=bt+2*ct;gu=bu+2*cu
  V,dV=pot(Q);W=2*k/3*V;E=np.exp(2*s)
  fb=bu*gu-bt*gt+E*W;fc=cu*gu-ct*gt+E*(W-np.exp(-2*C))
  tt=(qt*qt).sum(axis=0);zz=(qu*qu).sum(axis=0)
  fs=.5*(-fb-2*fc-bt*bt+bu*bu-2*ct*ct+2*cu*cu+k*(zz-tt)+2*E*W)
  acc=ZZ.copy();acc[:3]+=np.array([fs,fb,fc]);acc[3:]+=qu*gu-qt*gt-E*dV
  if not diag:return np.stack((T,acc)).ravel()
  def norm(*terms):return np.max(abs(sum(terms))/(1+sum(abs(a) for a in terms)))
  hm=norm(-acc[1]-2*acc[2],-ZZ[1]-2*ZZ[2],2*st*gt,2*su*gu,-bt**2,-bu**2,-2*ct**2,-2*cu**2,-k*(tt+zz))
  mom=norm(-D(gt),su*gt,st*gu,-bt*bu,-2*ct*cu,-k*(qt*qu).sum(axis=0))
  def H(j):
   a=T[j];c=Z[j]
   return ((acc[j]+a*a-st*a-su*c)**2+(ZZ[j]+c*c-st*a-su*c)**2-2*(D(a)+a*c-su*a-st*c)**2)/E**2
  K=4*(fs/E)**2+4*(H(1)+2*H(2))+4*(np.exp(-2*C)+(ct*ct-cu*cu)/E)**2+8*((bt*ct-bu*cu)/E)**2
  R=np.exp(C-A)/rh;rho=Q[0]+1j*Q[1]
  wind=np.angle(np.roll(rho,-1)/rho).sum()/(2*np.pi)
  return [min(R),max(R),period*np.exp(s).mean()/L,np.exp(2*C+s).mean()/area0,max(np.exp(-s)*ct),max(V),min(abs(rho)),wind,max(abs(K)),K[0],hm,mom,s[0],max(abs(np.exp(s-A)-1)),np.mean(np.exp(B+2*C)*ct),np.mean(np.exp(B+2*C)*E*(W-np.exp(-2*C))),np.mean(np.exp(B+2*C)*(bt-ct)),np.mean(np.exp(B)*E),max(np.exp(-s)*(st+2*ct)),min(np.exp(-s)*ct)]
 P=np.zeros((7,n));T=P.copy()
 f=mu/r0-1+h*r0*r0;root=np.sqrt(f)
 P[:3]=[A+np.log(b),A+np.log(root),A+np.log(r0)]
 P[3:5]=[x,y];area0=np.exp(2*P[2]+P[0]).mean()
 P[5]=shift
 T[0]=p
 T[5]=amp*np.cos(2*np.pi*np.arange(n)/n)/rh
 T[6]=amp*np.sin(2*np.pi*np.arange(n)/n)/rh
 gt=speed*((mu/r0**2-2*h*r0)/(2*root)-2*root/r0)+3*p*(A-A.mean())
 V=pot(P[3:])[0]
 d0=2*k*np.exp(2*A)*(1+.25*(x*x+y*y))*shift**2+6*h-2/r0**2+(b*b-1)*(2*k*np.exp(2*A)*V-2/r0**2)+k*(T[3:]**2).sum(axis=0)
 if speed==0:gt=np.full(n,-np.sqrt(1/rh**2+1.5*max(0.,max(d0))))
 disc=gt**2-1.5*(d0-2*p*gt)
 if min(disc)<0:return None
 T[2]=(gt-np.sqrt(disc))/3;T[1]=gt-2*T[2]
 def stop(t,u):return np.min(u.reshape(2,7,n)[0,2]-A)-np.log(target*rh)
 stop.terminal=True
 u0=np.stack((P,T)).ravel()
 sol=solve_ivp(rhs,[0,3*rh],u0,rtol=2e-10,atol=2e-12,method='DOP853',max_step=min(.35*period/n,.02*rh)/fine,events=stop)
 assert sol.success
 data=np.array([[t]+rhs(t,u,True) for t,u in zip(sol.t,sol.y.T)])
 tau=cumulative_simpson(np.exp(data[:,13]),x=sol.t,initial=0)
 bal=data[:,15]-data[0,15]-cumulative_simpson(data[:,16],x=sol.t,initial=0)
 diff=data[:,17]-data[0,17]-cumulative_simpson(data[:,18],x=sol.t,initial=0)
 Q=sol.y.reshape(2,7,n,-1)[0,3:5]
 mat=np.exp(.5j*np.pi*np.arange(4)[:,None]*np.fft.fftfreq(n,1/n))
 pts=(mat@np.fft.fft(Q,axis=1)/n).real
 data=np.column_stack([data,tau,bal,diff,pts[0].T,pts[1].T])
 if save:np.savetxt(save,data,delimiter=',',header='t,rmin,rmax,length,area,maxH,maxV,minQ,wind,maxAbsK,K0,ham,mom,s0,maxMetricChange,I,source,J,sourceJ,maxTheta,minH,tau,balance,diff,x0,x1,x2,x3,y0,y1,y2,y3',comments='')
 return data
