from pathlib import Path
import os,csv
import numpy as np
from scipy.integrate import solve_ivp
os.chdir(Path(__file__).resolve().parent)
def matter(q,g):
 x,p,a,y=q;X=x*x+y*y
 U=X*(1+g+X*(g*X-2*g-.5))+.5*y*y+(1+.25*X)*p*p+(1.5+.25*X)*a*a
 F=2*(1+g)-(8*g+2)*X+6*g*X*X+.5*(p*p+a*a)
 return U,np.array([F*x,(2+.5*X)*p,(3+.5*X)*a,(1+F)*y])
def rhs(t,u,g,K):
 H,F=u[2:4];S=3*H+F;v=u[8:];U,du=matter(u[4:8],g)
 return np.r_[H,F,8*U-S*H-2*K*np.exp(-2*u[0]),8*U-S*F, v,-S*v-du]
def solve(H,F,A,g,tf,tol):
 K=2*(1+A*A)-H*H-H*F
 u=np.zeros(12);u[2:5]=[H,F,1];u[9:]=A/np.sqrt(3)
 def limit(t,u,*args):return min(5-abs(u[0]),5-abs(u[1]),50-abs(u[2]),50-abs(u[3]),100-u[8:]@u[8:])
 limit.terminal=True
 sol=solve_ivp(rhs,[0,tf],u,args=(g,K),method='DOP853',rtol=tol,atol=tol*.001,max_step=.01,events=limit,dense_output=True)
 assert sol.success
 t=np.linspace(0,sol.t[-1],401);y=sol.sol(t);a,b=np.exp(y[:2]);h,f=y[2:4];v=y[8:]
 E=matter(y[4:8],g)[0]+.5*np.sum(v*v,axis=0)
 err=np.max(abs(h*h+h*f+K/a**2-4*E)/(1+h*h+abs(h*f)+abs(K)/a**2+4*E))
 assert err<1e-7 and max(np.diff(a*h/b))<1e-7
 return t,a,b,h,f,E,err,sol
if __name__=='__main__':
 with open('curved.csv','w') as stream:
  w=csv.writer(stream);w.writerow('g H0 F0 A K0 end aEnd bEnd HEnd FEnd Emin EEnd residual'.split())
  for g in (1,8):
   for H in (-1,-.1,-.001,0):
    for F in (0,1,3,4):
     for A in (0,.1,.25):
      t,a,b,h,f,E,err,sol=solve(H,F,A,g,3,1e-11)
      if H==F==A==0:
       assert max(abs(a-1))<1e-8 and max(abs(b/np.cosh(2*t)-1))<1e-8
      if H<0 or A>0:assert h[-1]<0
      w.writerow([g,H,F,A,2*(1+A*A)-H*H-H*F,t[-1],a[-1],b[-1],h[-1],f[-1],min(E),E[-1],err])
