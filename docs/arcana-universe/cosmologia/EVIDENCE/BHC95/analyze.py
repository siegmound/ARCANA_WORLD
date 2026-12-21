from diag95 import *
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
old=root.parent/('BHC94' if (root.parent/'BHC94').exists() else 'v94')
def load(name):
 if name.startswith('ref'):
  a=pd.read_csv(old/'core.csv')
  return a[(a.eps==.6)&(a.N==int(name[3:]))&(a.ext==0)].reset_index(drop=True)
 return pd.read_csv(name+'.csv').iloc[:,:18]
def calc(name,domain='wide',tol=.01):
 a=load(name)
 if name.startswith('patch'):
  ref='ref'+name[5:8]
  start=int(round(a.t[0]/.05))
  a=pd.concat([load(ref).iloc[:start,:20].drop(columns=['ext','eps']),a],ignore_index=True)
 a['res30']=a[['H','M','GH']].max(axis=1)
 err=a.res30 if domain=='wide' else a.res10
 bad=np.flatnonzero((err>tol)|(a.t>1.35001))
 a=a.iloc[:bad[0] if len(bad) else len(a)].copy()
 if name.startswith('ref'):
  J=np.load('jets'+name[3:]+'.npz')['J'][:len(a)]
 else:
  J=pd.read_csv(name+'.csv')[['j'+str(i) for i in range(33)]].values[:len(a)]
 if name.startswith('patch'):
  J=np.vstack([np.load('jets'+name[5:8]+'.npz')['J'][:start],J])[:len(a)]
 vals=[]
 for i,t in enumerate(a.t):
  j=max(0,min(i-3,len(J)-7));sl=slice(j,j+7)
  dt=np.linalg.solve(np.vander(a.t.values[sl]-t,7,increasing=True),J[sl])[1]
  vals.append(direct(J[i],dt))
 a[['tx','tu','xx','xu','Kdirect']]=vals
 f=CubicSpline(a.t,a[['lapse','tx','tu','Rnn','K']])
 logK=CubicSpline(a.t,np.log(a.K))
 def rhs(t,w):
  alpha,X,U,R,K=f(t)
  x,y,v,u,p,q,d,b,tau,I,L,Ir,Lr=w
  return alpha*np.array([v,u,-X*x,-U*y,d,b,-X*p,-U*q,1,max(abs(X),abs(U)),I,abs(R),Ir])
 sol=solve_ivp(rhs,[0,a.t.max()],[1,1,0,0,0,0,1,1,0,0,0,0,0],dense_output=True,method='DOP853',rtol=1e-11,atol=1e-13,max_step=.01)
 assert sol.success
 def tab(t):
  x,y,v,u,p,q,d,b,tau,I,L,Ir,Lr=sol.sol(t)
  alpha,X,U,R,K=f(t).T
  return pd.DataFrame(dict(run=name,domain=domain,t=t,tau=tau,K=np.exp(logK(t)),KlinearScale=K,lapse=alpha,Tx=X,Tu=U,Rnn=R,Jx=x,Ju=y,V3=x**3,V4=x**3*y,theta3=3*v/x,theta4=3*v/x+u/y,vertexV=p**3*q,dVertex=3*p*p*d*q+p**3*b,I1=I,I2=L,R1=Ir,R2=Lr))
 z=tab(a.t.values);z['res30']=a.res30;z['res10']=a.res10;z['N']=a.N;z['Kdirect']=a.Kdirect
 points=[.3,.45,.5,.54,.56,.57,.58,.59,.595,.60,.605,.61,.62,.625,.63,.635]
 t=np.array([brentq(lambda j:sol.sol(j)[8]-p,0,a.t.max()) for p in points if p<z.tau.max()])
 peak=np.nan
 if z.dVertex.iloc[-1]<0:
  peak=brentq(lambda j:tab([j]).dVertex.iloc[0],.25,a.t.max())
 z['peakTau']=sol.sol(peak)[8] if np.isfinite(peak) else np.nan
 return z,tab(t)
names=['ref128','ref192','ref256','ref320','alt128','alt192','alt256','harmAMR','altAMR','reverse192']
if __name__=='__main__':
 pairs=[calc(n,d) for n in names for d in ['wide','inner']]
 pairs.extend(calc('patch%d_%d'%(n,w),'inner') for n in (192,256) for w in (20,26))
 for k,fn in enumerate(['tracks','matched']):
  pd.concat([p[k] for p in pairs]).to_csv(fn+'.csv',index=False)
