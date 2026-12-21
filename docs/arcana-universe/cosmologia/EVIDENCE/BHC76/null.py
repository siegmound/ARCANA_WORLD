import numpy as np,csv
from pathlib import Path
def run(n,amp):
 h=.4/n
 u=np.linspace(-.65,-.25,n+1)[:,None]; v=np.linspace(-.2,.2,n+1)[None,:]
 Z=1-u*v; R=(1+u*v)/Z
 Y=np.zeros((n+1,n+1,3));Y[:,:,0]=R;Y[:,:,1]=np.log(2/Z);Y[:,:,2]=1.
 for line,rp in [(Y[0,:],2*u[0,0]/Z[0,:]**2),(Y[:,0],2*v[0,0]/Z[:,0]**2)]:
  z=np.linspace(0,np.pi,n+1)
  line[:,2]+=amp*np.sin(z)**4
  b=2*line[:,0]*(amp*4*np.pi/.4*np.sin(z)**3*np.cos(z))**2/rp
  line[1:,1]+=np.cumsum(h*(b[:-1]+b[1:])/2)
 for k in range(2,2*n+1):
  i=np.arange(max(1,k-n),min(k-1,n)+1); j=k-i
  A,B,C=Y[i-1,j-1],Y[i,j-1],Y[i-1,j]
  T=B+C-A;D=T
  for _ in range(5):
   r,s,x=((A+B+C+D)/4).T
   a,_,p=((B-A+D-C)/(2*h)).T
   b,_,q=((C-A+D-B)/(2*h)).T
   e=np.exp(2*s);U=x*x*(2+x*x*(x*x-2.5))
   dr=-2*(a*b+e/4)/r+2*U*r*e
   ds=-1.5*dr/r-6*p*q+2*U*e
   dx=-1.5*(a*q+b*p)/r-e*x*(4+x*x*(6*x*x-10))/4
   D=T+h*h*np.stack([dr,ds,dx],axis=1)
  Y[i,j]=D
 r,s,x=Y.transpose(2,0,1)
 g=lambda a,i:np.gradient(a,h,axis=i,edge_order=2)
 a,b=g(r,0),g(r,1)
 res=max(np.max(abs((g(g(r,i),i)-2*g(s,i)*g(r,i)+4*r*g(x,i)**2)[2:-2,2:-2])) for i in [0,1])
 m=r*r*(1+4*a*b*np.exp(-2*s))
 assert np.isfinite(Y).all() and b.max()<0 and a[-1,0]<0<a[-1,-1]
 return [n,amp,np.max(abs(r-R)),res,np.max(abs(m-r**4)),np.interp(0,a[-1],v[0]),np.max(abs(x-1))]
with Path(__file__).with_name('null.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['N','amp','deltaR','constraint','deltaMass','vZero','deltaX'])
 for amp in [0,.003,.01]:
  for n in [64,128,256]:
   w.writerow(run(n,amp))
