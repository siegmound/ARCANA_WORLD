import os
for t in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[t]='1'
import numpy as np
from pathlib import Path
os.chdir(Path(__file__).parent)
L=6.752800511497059;k=.01
def D(q,h):
 a,b=np.roll(q,-1,-1),np.roll(q,1,-1)
 return (8*(a-b)-np.roll(a,-1,-1)+np.roll(b,1,-1))/(12*h)
def deriv(s,h,checks=False):
 q,p=s
 A,B,x,y=q[:4];H,G,u,v=p[:4]
 grad=D(q,h);a,b,c,d=grad[:4]
 l,r=np.roll(q,-1,-1),np.roll(q,1,-1)
 lap=(16*(l+r)-30*q-np.roll(l,-1,-1)-np.roll(r,1,-1))/(12*h*h)
 aa,bb,cc,dd=lap[:4]
 X=x*x+y*y;V=X*(9+X*(8*X-16.5))+.5*y*y-2;F=18-66*X+48*X*X
 E=np.exp(2*B);C=K*np.exp(2*(B-A))
 if checks:
  ham=3*(-aa-2*a*a+b*a+H*H+H*G+C)-k*(.5*(u*u+v*v+c*c+d*d)+E*V)
  mom=3*(-D(H,h)+b*H+G*a-H*a)-k*(u*c+v*d)
  return np.max(abs(ham)),np.max(abs(mom))
 T=H*H-a*a;R=2*k/3*E*V
 probes=lap[4:]+3*(a*grad[4:]-H*p[4:])-E*(np.array([2,2,3,3])[:,None]+.5*X)*q[4:]
 return np.array([p,[aa-3*T+R-2*C,bb+3*T+3*C-.5*R-.5*k*(u*u+v*v-c*c-d*d),cc+3*(a*c-H*u)-E*x*F,dd+3*(a*d-H*v)-E*y*(F+1),*probes]])
def run(N,mode,P,H0=-.05,end=3.5):
 h=L/N;z=np.arange(N)*2*np.pi/N
 s=np.zeros((2,8,N));A,B,x,y=s[0,:4];H,G,u,v=s[1,:4]
 s[0,4::2]=1;s[1,5::2]=np.sqrt([2.5,3.5])[:,None]
 x[:]=1;H[:]=H0
 if mode=='wave':v[:]=P*np.cos(z)
 if mode=='bias':v[:]=P*(1+np.cos(z))/2
 if mode=='uniform':v[:]=P
 if mode=='radial':u[:]=-P*np.cos(z)
 if mode=='mixed':
  rng=np.random.default_rng(92)
  for w in (u,v):
   f=sum(np.cos(j*z+rng.uniform(0,2*np.pi))/j for j in range(1,5))
   w[:]=P*f/np.sqrt(2*np.mean(f*f))
 if H0: G[:]=k*(.5*(u*u+v*v)-1.5)/(3*H)-H-K/H
 m=int(np.ceil(.05/(.32*h)));dt=.05/m
 for i in range(round(end/.05)+1):
  yield i*.05,s,deriv(s,h,True)
  if i==round(end/.05):break
  for _ in range(m):
   f=deriv(s,h);g=deriv(s+dt*f/2,h);j=deriv(s+dt*g/2,h);l=deriv(s+dt*j,h)
   s=s+dt/6*(f+2*g+2*j+l)
   if not np.isfinite(s).all():raise ValueError
def test(args):
 global K
 N,K,P=args
 h=L/N;out=[]
 for t,s,err in run(N,'bias',P,end=5):
  A,B,x,y=s[0,:4];H,G,u,v=s[1,:4]
  if max(err)>.001 or abs(H).max()>1 or abs(B).max()>1.3:break
  a,b,c,d=D(s[0,:4],h)
  j=np.flatnonzero((x<0)!=(np.roll(x,-1)<0));l=(j+1)%N
  f=x[j]/(x[j]-x[l])
  def at(F):return F[j]*(1-f)+f*F[l]
  speed=-at(u)/at(c);ok=abs(speed)<1
  theta=(3*np.exp(-at(B))*(at(H)+speed*at(a)))[ok]/np.sqrt(1-speed[ok]**2)
  # Compute null residual from independently differentiated flux
  acc=deriv(s,h)[1,0];S=np.exp(A-2*B)
  errnull=[]
  for e in (-1,1):
   flux=S*(H+e*a)
   eq=S*((H-2*G)*(H+e*a)+acc+e*D(H,h))+e*D(flux,h)+k/3*S*((u+e*c)**2+(v+e*d)**2)
   errnull.append(abs(eq).max())
  out.append([N,K,P,t,*err,*errnull,max(S*(H+abs(a))),max(3*np.exp(-B)*(H+abs(a))),len(j),sum(ok),max(theta,default=np.nan),np.sum(np.exp(B))*h,np.min(np.hypot(x-1,y)),np.min(np.hypot(x+1,y))])
 return out
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(4) as pool:
  rows=pool.map(test,[(n,C,P) for n in (192,384,768) for C in (-.01,-.0025,0,.0025,.01) for P in (0,1.5)])
 np.savetxt('curved.csv',np.vstack(rows),delimiter=',',comments='',header='N,K,P,t,ham,mom,resMinus,resPlus,flux,maxRate,roots,timelike,theta,length,plus,minus')
