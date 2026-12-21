import os,csv
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
os.chdir(Path(__file__).parent.resolve())
def test(g,x0,tol):
 U=lambda x:x*x*(1+g+x*x*(-.5-2*g+g*x*x))
 D=lambda x:2*x*(1+g+x*x*(-1-4*g+3*g*x*x))
 def rhs(r,y):
  m,d,x,p,I=y
  f=1-m/r**2
  a=8*r**3*(U(x)+.5*f*p*p)
  b=4*r*p*p
  fp=2*m/r**3-a/r**2
  return a,b,p,(D(x)-(fp+f*(3/r+b))*p)/f,r*np.exp(d)
 def end(r,y):return .98-y[0]/r**2
 end.terminal=True
 e=1e-5
 ini=[2*U(x0)*e**4,D(x0)**2*e**4/16,x0+e**2*D(x0)/8,e*D(x0)/4,e**2/2]
 sol=solve_ivp(rhs,[e,2],ini,events=end,method='DOP853',rtol=tol,atol=tol*1e-3,max_step=.005)
 assert sol.success
 r=sol.t;m,d,x,p,I=sol.y
 f=1-m/r**2
 a,b,*_=rhs(r,sol.y)
 C=r**3*np.exp(d)*(2*m/r**3-a/r**2+2*b*f-2*f/r)
 err=max(abs(C+4*I)/(1+4*I))
 assert err<1e-6 and np.all(C<0)
 if x0 in [0,1]:assert max(abs(f-(1-x0*r*r)))<1e-9
 return [r[-1],f[-1],d[-1],x[-1],p[-1],err]
with open('static.csv','w') as stream:
 w=csv.writer(stream);w.writerow('gamma x0 tol radius f delta x dx identityError'.split())
 for g in (1,8):
  for x in (0,.6,.9,.99,1,1.01):
   for t in (1e-9,1e-11):
    row=test(g,x,t)
    if t==1e-11:assert np.allclose(row[:5],prev[:5],rtol=1e-6,atol=1e-7)
    w.writerow([g,x,t]+row);prev=row
