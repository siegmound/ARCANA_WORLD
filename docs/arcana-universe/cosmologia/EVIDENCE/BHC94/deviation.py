from pathlib import Path
import os
os.chdir(Path(__file__).parent)
import numpy as np,pandas as pd
from scipy.interpolate import CubicSpline
from scipy.integrate import solve_ivp
def solve(z):
 z=z[z.t<=1.301]
 f=CubicSpline(z.t,z[['lapse','tx','tu']])
 def rhs(t,w):
  alpha,X,U=f(t);a,b,v,u,_=w
  return alpha*np.array([v,u,-X*a,-U*b,1])
 a,b,v,u,tau=solve_ivp(rhs,[0,z.t.max()],[1,1,0,0,0],t_eval=z.t,method='DOP853',rtol=1e-11,atol=1e-13,max_step=.01).y
 return z.assign(tau=tau,Jx=a,Ju=b,volume3=a**3,volume4=a**3*b,theta3=3*v/a,theta4=3*v/a+u/b,ricErr=abs(3*z.tx+z.tu-z.Rnn)/abs(z.Rnn))
if __name__=='__main__':
 d=pd.read_csv('core.csv')
 pd.concat([solve(z) for _,z in d.groupby(['N','ext','eps'])]).to_csv('jacobi.csv',index=False)
