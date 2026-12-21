import os
for t in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[t]='1'
import background as bg
from background import np,fields,solve_bvp
from scipy.integrate import simpson
from scipy.optimize import brentq
from scipy.linalg import eig_banded,eigh_tridiagonal
import csv
bg.k=.01
def kink(L=14,amp=1,width=1):
 t=np.linspace(0,L,int(50*L)+1)
 def rhs(_,v):
  x,y,a,b=v
  U,p,q,*_=fields(x,y,8)
  return np.array([a,b,p,q])
 def bc(a,b):return np.array([a[0],a[3],b[0]-1,b[1]])
 x=np.tanh(t/width);y=amp/np.cosh(t/width)
 return solve_bvp(rhs,bc,t,np.array([x,y,(1-x*x)/width,-x*y/width]),tol=2e-9,max_nodes=12000)
def profile(sol,t):
 x,y,a,b=sol.sol(abs(t));sg=np.where(t<0,-1.,1.)
 return sg*x,y,a,sg*b
def props(sol,L):
 t=np.linspace(-L,L,20001);x,y,a,b=profile(sol,t)
 U=fields(x,y,8)[0]-.5
 kin=.5*(a*a+b*b);en=kin+U
 return np.array([x[10000],y[10000],a[10000],simpson(en,x=t),2*brentq(lambda z:np.interp(z,t,en)-en.max()/2,0,L),max(abs(kin-U)),en.max()])
def modes(sol,L,h):
 t=np.linspace(-L,L,round(2*L/h)+1)[1:-1];x,y,*_=profile(sol,t)
 U,P,Q,A,B,C=fields(x,y,8)
 diag=np.stack([A,C],axis=1).ravel()+2/h**2
 ab=np.zeros((3,len(diag)));ab[0]=diag;ab[1,::2]=B;ab[2,:]=-1/h**2
 lam=eig_banded(ab,lower=True,select='i',select_range=(0,4),eigvals_only=True)
 m=eigh_tridiagonal(2/h**2+2+.5*(x*x+y*y),np.full(len(t)-1,-1/h**2),eigvals_only=True,select='i',select_range=(0,1))
 return np.r_[lam,m]
if __name__=='__main__':
 for amp in (1.,.75,.5,.25):
  s=kink(12,amp);print(amp,s.success,s.y[:,0],s.message,flush=True)
  if s.success:print(props(s,12),modes(s,12,.025))
