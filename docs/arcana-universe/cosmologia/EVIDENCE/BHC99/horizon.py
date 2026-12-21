from pathlib import Path
import sys,os
project97=Path(__file__).parent.resolve()
def folder(n):return project97.parent/('BHC'+n if (project97.parent/('BHC'+n)).exists() else 'v'+n)
sys.path.insert(0,str(folder("88")))
from check import *
from scipy.interpolate import RectBivariateSpline
from scipy.optimize import root
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
names=['n256_0_8','n256_1_8','n320_0_8']
from check import diag
def measure(v,n,e,amp):
 h,r,u,J,B=grid(n,e);r=r[:len(v)];J=J[:len(v)]
 a=v.transpose(2,0,1);t,b,c,g,k0,l,A,x,y,p,m=a[:11]
 det=g*l-k0*k0;vr=(l*b-k0*c)/det;vu=(g*c-k0*b)/det
 al=np.sqrt(-t+b*vr+c*vu)
 data=np.zeros(v.shape[:2]+(16,));f=data.transpose(2,0,1)
 f[:3]=a[3:6];f[3]=np.log(A)/2;f[4:8]=a[7:11]
 _,_,_,D,d,gg,I,_,_,G,z,_=diag.parts(data,r,J,B)
 for i in range(2):
  for j in range(i,2):
   f[8+i+j]=(a[14+i+j]-D(a[1+j],i,j==0)-D(a[1+i],j,i==0)+2*(G[0,i,j]*b+G[1,i,j]*c))/(2*al)
 f[11]=(.5*a[17]/A-vr*z[0]-vu*z[1])/al
 f[12:]=(a[18:]-vr*d[0,4:8]-vu*d[1,4:8])/al
 parts=diag.parts(data,r,J,B)
 _,_,_,_,_,g,I,P,H,G,z,_=parts
 diag.diagnostic(parts)
 U=(u+period/2)%period-period/2
 rho=np.hypot(r,U)
 mask=(rho>=.75)&(rho<1.36)
 X=x*x+y*y
 V=X*(9+X*(8*X-16.5))+.5*y*y+(1+.25*X)*(p*p+m*m)+.5*m*m-2
 pi2=(f[12:]**2).sum(0)
 grad2=np.einsum('ijab,ikab,jkab->ab',I,d[:,4:8],d[:,4:8])
 den=(pi2+grad2)/2+V
 flux=np.einsum('kab,ikab->iab',f[12:],d[:,4:8])
 dec=den**2-np.einsum('ijab,iab,jab->ab',I,flux,flux)
 sec=pi2-2*V/3
 def witness(q):
  ii,jj=np.unravel_index(np.argmin(np.where(mask,q,np.inf)),q.shape)
  return [q[ii,jj],r[ii,0],U[0,jj]]
 energy=[*witness(den),*witness(dec),*witness(sec),V[mask].min(),V[mask].max(),diag.violations[:,mask].max()]
 ix=np.argsort(U[0]);ru=r[:,0];Z=U[0,ix];keep=abs(Z)<1.39
 def spline(q,odd=0):
  a=q[:,ix][:,keep];return RectBivariateSpline(np.r_[-ru[:6][::-1],ru],Z[keep],np.vstack([(-1)**odd*a[:6][::-1],a]),kx=5,ky=5)
 fs=[spline(q,j) for q,j in [(g[0,0],0),(g[0,1],1),(g[1,1],0),(P[0,0],0),(P[0,1],1),(P[1,1],0),(H,0),(f[3],0)]]
 def evaluate(co,chi,shift=0):
  w=2*np.arange(len(co));C=chi[:,None]*w
  R=np.cos(C)@co+shift;D=-np.sin(C)@(w*co);DD=-np.cos(C)@(w*w*co)
  a,b=np.sin(chi),np.cos(chi);xx,yy=R*a,R*b
  val=lambda s,i=0,j=0:s.ev(xx,yy,dx=i,dy=j)
  E,F,L,P0,P1,P2,H,Z=map(val,fs)
  det=E*L-F*F;nr=a-D*b/R;nu=b+D*a/R
  sr=(L*nr-F*nu)/det;su=(E*nu-F*nr)/det
  mag=np.sqrt(sr*nr+su*nu);sr/=mag;su/=mag
  vr=D*a+R*b;vu=D*b-R*a;ar=(DD-R)*a+2*D*b;au=(DD-R)*b-2*D*a
  ll=E*vr**2+2*F*vr*vu+L*vu**2
  Er,Fr,Lr=[val(s,1) for s in fs[:3]];Eu,Fu,Lu=[val(s,0,1) for s in fs[:3]]
  Cr=.5*Er*vr**2+Eu*vr*vu+(Fu-.5*Lr)*vu**2
  Cu=(Fr-.5*Eu)*vr**2+Lr*vr*vu+.5*Lu*vu**2
  J=-((nr*ar+nu*au)/mag+sr*Cr+su*Cu)/ll+2*(sr*(1/xx+val(fs[7],1))+su*val(fs[7],0,1))
  T=2*H+(P0*vr**2+2*P1*vr*vu+P2*vu**2)/ll
  return T+J,T-J,R,4*np.pi*xx**2*np.exp(2*Z)*np.sqrt(ll)
 return evaluate,energy
def scan(name):
 os.chdir(folder('88'));n=int(name[1:4]);data=states(name)[:29];out=[];en=[]
 for j,s in enumerate(data):
  ev,row=measure(s,n,.2,0);en.append([.05*j,*row])
  if j<4:continue
  for modes in (6,12):
   chi=(np.arange(modes)+.5)*np.pi/(2*modes)
   init=np.zeros(modes);init[0]=.78+.38*(j-4)*.05
   sol=root(lambda c:ev(c,chi)[0],init,tol=1e-10)
   assert max(abs(sol.fun))<1e-7,(name,j,sol.message)
   angles=(np.arange(800)+.5)*np.pi/800
   p,m,r,A=ev(sol.x,angles);b=ev(sol.x,angles,-.005)[0];f=ev(sol.x,angles,.005)[0]
   out.append([j*.05,modes,r.min(),r.max(),np.pi*A.mean(),abs(p).max(),m.max(),b.max(),f.min(),*np.pad(sol.x,(0,12-modes))])
 pd.DataFrame(out,columns='t modes lo hi area residual inMax innerMax outerMin'.split()+['c'+str(i) for i in range(12)]).to_csv(project97/(name+'_mots.csv'),index=False)
 pd.DataFrame(en,columns='t density rd ud fluxMargin rf uf sec rs us minV maxV violations'.split()).to_csv(project97/(name+'_energy.csv'),index=False)
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:list(pool.map(scan,names))
