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
 E=np.exp(2*B)
 if checks:
  ham=3*(-aa-2*a*a+b*a+H*H+H*G)-k*(.5*(u*u+v*v+c*c+d*d)+E*V)
  mom=3*(-D(H,h)+b*H+G*a-H*a)-k*(u*c+v*d)
  return np.max(abs(ham)),np.max(abs(mom))
 T=H*H-a*a;R=2*k/3*E*V
 probes=lap[4:]+3*(a*grad[4:]-H*p[4:])-E*(np.array([2,2,3,3])[:,None]+.5*X)*q[4:]
 return np.array([p,[aa-3*T+R,bb+3*T-.5*R-.5*k*(u*u+v*v-c*c-d*d),cc+3*(a*c-H*u)-E*x*F,dd+3*(a*d-H*v)-E*y*(F+1),*probes]])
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
 if H0: G[:]=k*(.5*(u*u+v*v)-1.5)/(3*H)-H
 m=int(np.ceil(.05/(.32*h)));dt=.05/m
 for i in range(round(end/.05)+1):
  yield i*.05,s,deriv(s,h,True)
  if i==round(end/.05):break
  for _ in range(m):
   f=deriv(s,h);g=deriv(s+dt*f/2,h);j=deriv(s+dt*g/2,h);l=deriv(s+dt*j,h)
   s=s+dt/6*(f+2*g+2*j+l)
   if not np.isfinite(s).all():raise ValueError
cases=[('wave',0)]+[(m,P) for m in ['uniform','wave','bias','radial','mixed'] for P in [.5,1,1.5,2]]
def save(arg):
 global k
 N,mode,P,H=arg
 k=.01 if H else 0.
 t,s,c=zip(*run(N,mode,P,H))
 np.savez(f'{mode}_{P}_{N}_{H}.npz',t=t,s=s,c=c)
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(4) as pool:
  pool.map(save,[(N,m,p,-.05) for N in [96,192] for m,p in cases]+[(384,m,p,-.05) for m,p in cases]+[(N,"bias",p,H) for H in [0,-.025,.05] for p in (1,1.5,2) for N in (192,384)]+[(768,"bias",p,-.05) for p in (1.5,2)])
