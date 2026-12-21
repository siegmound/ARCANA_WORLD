import os
from pathlib import Path
import numpy as np
from scipy.integrate import solve_bvp
os.chdir(Path(__file__).parent.resolve())
k=12.
def fields(x,y,g):
 s=x*x+y*y
 U=s*(1+g+s*(g*s-.5-2*g))+.5*y*y
 f=2*(1+g)-(8*g+2)*s+6*g*s*s
 d=-(16*g+4)+24*g*s
 return U,x*f,y*(f+1),f+d*x*x,d*x*y,1+f+d*y*y
def solve(g,Lam,guess=1.,tol=1e-8,init=None):
 def rhs(t,u,p):
  x,y,v,w,A,B=u
  U,X,Y,*_=fields(x,y,g)
  return np.exp(p[0])*np.array([v,w,X-4*B*v,Y-4*B*w,B,-k/3*(v*v+w*w)-p[1]*np.exp(-2*A)])
 def bc(a,b,p):
  return np.array([a[1],a[2],a[4],a[5],b[0],b[3],b[5],p[1]+k/6*(.5*a[3]**2-fields(a[0],0,g)[0]-Lam)])
 t=np.linspace(0,1,81)
 if init is None:
  f=guess;u=t*np.pi/2
  y=np.array([np.cos(u),np.sin(u),-f*np.sin(u),f*np.cos(u),0*t,0*t])
  p=[np.log(np.pi/2/f),-k/3*f*f]
 else:y=init.sol(t);p=init.p
 with np.errstate(all='ignore'):
  return solve_bvp(rhs,bc,t,y,p=p,tol=tol,max_nodes=3500)
def profile(sol,n):
 t=np.arange(n)*4/n
 x,y,v,w,A,B=sol.sol(1-abs(t%2-1))
 sx=np.where((t>1)&(t<3),-1,1);sy=np.where(t>=2,-1,1)
 return x*sx,y*sy,v*sy,w*sx,A,B*sx*sy
