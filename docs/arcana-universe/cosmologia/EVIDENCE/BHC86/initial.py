import os
for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
from background import *
import background as bg
from scipy.integrate import cumulative_simpson
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize_scalar
bg.k=k=.01
sol=bg.solve(8,-2,1.,2e-8)
assert sol.success
q=np.sqrt(-sol.p[1]);L=4*np.exp(sol.p[0])
x,y,xp,yp,A,B=bg.profile(sol,8192)
samples=np.array([A,x,y]);samples=np.column_stack([samples,samples[:,0]])
axis=cumulative_simpson(np.exp(-samples[0]),dx=L/8192,initial=0)
period=axis[-1];warp=CubicSpline(axis,samples,axis=1,bc_type='periodic')
w=.30
def data(r,u,amp):
 A,x,y=warp(u);Au=warp(u,1)[0]
 S=np.sinh(q*r)/q;D=q/np.tanh(q*r)
 d=np.sqrt(r*r+w*w);m=2*np.pi/period
 Y=m*d;X=m*u
 g=np.pi/period*np.sinh(Y)/(d*(np.cosh(Y)-np.cos(X)))
 a=m/np.tanh(Y)-1/d-m*np.sinh(Y)/(np.cosh(Y)-np.cos(X))
 da=-m*m/np.sinh(Y)**2+1/d**2-m*m*(1-np.cosh(Y)*np.cos(X))/(np.cosh(Y)-np.cos(X))**2
 gr=g*a*r/d;gu=-g*m*np.sin(X)/(np.cosh(Y)-np.cos(X))
 lap=-w*w*(g*(a*a+da)/d**2-g*a/d**3)
 j=amp*w*w*r/S
 psi=1+j*g
 V=bg.fields(x,y,8)[0]-2
 delta=np.exp(-2*A)*j*(lap-q*q*g+2*Au*gu)
 p2=(-6*delta-2*k*V*(psi**3-psi))/(k*psi**3)
 if np.min(p2)<-1e-10:raise ValueError(np.min(p2))
 H=np.exp(A)*psi
 return H,S,x,y,np.sqrt(np.maximum(0,p2)),(j*(gr+g*(1/r-D)))/psi,Au+j*gu/psi
def sphere(R,amp):
 t=np.linspace(.0001,np.pi-.0001,401)
 r=R*np.sin(t);u=R*np.cos(t)
 H,S,_,_,_,dr,du=data(r,u,amp)
 return (1/R+2*q/np.tanh(q*r)*np.sin(t)+3*(dr*np.sin(t)+du*np.cos(t)))/H
def make(n,amp):
 h=period/n
 r=h*(.5+np.arange(n//2))[:,None];u=h*np.arange(n)[None,:]
 H,S,x,y,p,*_=data(r,u,amp)
 z=np.zeros((n//2,n,16));z[:,:,0]=z[:,:,2]=H*H;z[:,:,3]=np.log(H*S/r);z[:,:,4]=x;z[:,:,5]=y;z[:,:,14]=p
 z.tofile('input.bin')
 return h
if __name__=='__main__':
 print(q,L,period)
 for amp in (0,4,6,8,8.5,9,10,12,16):
  make(128,amp)
  t=minimize_scalar(lambda t:max(sphere(t,amp)),bounds=(.2,.9),method='bounded')
  print(amp,t.x,t.fun,min(sphere(t.x,amp)))
