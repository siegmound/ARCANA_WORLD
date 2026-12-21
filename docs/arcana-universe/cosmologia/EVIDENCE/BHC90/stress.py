from pathlib import Path
import sys,os,csv
root=Path(__file__).resolve().parent
src=root.parent/('BHC88' if (root.parent/'BHC88').exists() else 'v88')
sys.path.insert(0,str(src))
from check import *
from scipy.interpolate import RectBivariateSpline
from scipy.optimize import brentq
os.chdir(src)
def compute(v,n,points,zeros=False):
 h,r,u,J,B=grid(n,.2);r=r[:len(v),0];u=np.roll(u[0],n//2);u[:n//2]-=period
 v=np.roll(v,n//2,axis=1)
 mask=(r<1.46);um=abs(u)<1.53
 spl=[RectBivariateSpline(r[mask],u[um],q[mask][:,um],kx=5,ky=5) for q in v.transpose(2,0,1)]
 p=points.copy()
 tags=['levels']*len(p)
 if zeros:
  for i,key in enumerate(['x','y','phi']):
   # all zeros in r along meridional lines, including symmetry axis u=0 only for x,phi
   for z in np.arange(0,1.351,.025):
    if i==1 and z==0:continue
    line=np.linspace(.18,1.35,200)
    f=spl[7+i](line,z).ravel()
    if np.max(abs(f))<1e-10:continue
    for j in np.flatnonzero(f[1:]*f[:-1]<0):
     a=brentq(lambda w:spl[i+7].ev(w,z),line[j],line[j+1])
     if np.hypot(a,z)>=.60:
      p.append((a,z));tags.append(key)
 x,y=np.array(p).T
 def ev(i,a=0,b=0):return spl[i].ev(x,y,dx=a,dy=b)
 vec=lambda i:np.array([ev(i,1,0),ev(i,0,1)]).T
 hes=lambda i:np.array([ev(i,2),ev(i,1,1),ev(i,1,1),ev(i,0,2)]).T.reshape(-1,2,2)
 dot=lambda a,b:(a*b).sum(1)
 mul=lambda M,v:np.einsum('ijk,ik->ij',M,v)
 mat=lambda i:np.array([ev(i),ev(i+1),ev(i+1),ev(i+2)]).T.reshape(-1,2,2)
 g=mat(3);I=np.linalg.inv(g)
 bc=np.array([ev(1),ev(2)]).T;beta=mul(I,bc);alpha=np.sqrt(dot(beta,bc)-ev(0))
 dg=np.stack([vec(i) for i in [3,4,4,5]],1).reshape(-1,2,2,2)
 C=np.einsum('ijl,ilpq->ijpq',I,.5*(dg+dg.swapaxes(2,3)-dg.transpose(0,3,1,2)))
 db=np.stack([vec(1),vec(2)],1)
 P=(mat(14)-db-db.transpose(0,2,1)+2*np.einsum('il,ilpq->ipq',bc,C))/(2*alpha[:,None,None])
 z=.5*vec(6)/ev(6)[:,None];z[:,0]+=1/x
 H=(.5*ev(17)/ev(6)-dot(beta,z))/alpha
 Q=np.stack([ev(j) for j in (7,8,9)],1)
 X=Q[:,0]**2+Q[:,1]**2
 pot=X*(9+X*(8*X-16.5))+.5*Q[:,1]**2+(1+.25*X)*Q[:,2]**2-2
 grad=np.stack([vec(j) for j in (7,8,9)],1)
 dnQ=(np.stack([ev(j+11) for j in (7,8,9)],1)-np.einsum('ijk,ik->ij',grad,beta))/alpha[:,None]
 out={}
 for i,key in enumerate(['x','y','phi','X','phase','slice']):
  if i<3:d=vec(7+i);dt=ev(18+i);dd=hes(7+i)
  elif i==3:
   d=sum(ev(j)[:,None]*vec(j) for j in (7,8));dt=sum(ev(j)*ev(j+11) for j in (7,8))
   dd=sum(ev(j)[:,None,None]*hes(j)+vec(j)[:,:,None]*vec(j)[:,None,:] for j in (7,8))
  elif i==4:
   d=ev(7)[:,None]*vec(8)-ev(8)[:,None]*vec(7);dt=ev(7)*ev(19)-ev(8)*ev(18)
   dd=ev(7)[:,None,None]*hes(8)-ev(8)[:,None,None]*hes(7)
  else:
   d=np.c_[x*0,x*0+1];dt=x*0;dd=np.zeros_like(g)
  dn=(dt-dot(beta,d))/alpha
  m=mul(I,d);mag=np.sqrt(dot(d,m))
  s=np.maximum(mag,1e-14)
  m=m/s[:,None];vrel=-dn/s
  l=np.c_[d[:,1],-d[:,0]];l=l/np.maximum(np.sqrt(dot(l,mul(g,l))),1e-14)[:,None]
  K=dot(l,mul(dd-np.einsum('il,ilpq->ipq',d,C),l))/s
  gamma=np.full(len(p),np.nan)
  ok=(abs(vrel)<1)&(mag>1e-10)
  gamma[ok]=1/np.sqrt(1-vrel[ok]**2)
  ha=gamma*(H+vrel*dot(m,z));hl=gamma*(dot(l,mul(P,l))+vrel*K)
  mq=np.einsum('ijk,ik->ij',grad,m);lq=np.einsum('ijk,ik->ij',grad,l)
  wq=gamma[:,None]*(dnQ+vrel[:,None]*mq)
  nq=gamma[:,None]*(mq+vrel[:,None]*dnQ)
  wt=dot(wq,wq);lt=dot(lq,lq);nt=dot(nq,nq)
  rho=.5*(wt+lt+nt)+pot
  omega=wt-rho
  # Hessian of phi in the orthonormal frame. KG fixes the n,n entry.
  hsp=hes(9)-np.einsum('il,ilpq->ipq',vec(9),C)-dnQ[:,2,None,None]*P
  hang=dot(mul(I,z),vec(9))-H*dnQ[:,2]
  hmm=dot(m,mul(hsp,m));hll=dot(l,mul(hsp,l))
  hnn=hmm+hll+2*hang-(2+.5*X)*Q[:,2]
  gradalpha=(-vec(0)+2*np.einsum('nij,ni->nj',db,beta)-np.einsum('nijk,ni,nj->nk',dg,beta,beta))/(2*alpha[:,None])
  dbeta=I@(db-np.einsum('nijk,nj->nik',dg,beta))
  gradpi=(vec(20)-np.einsum('nij,ni->nj',dbeta,vec(9))-mul(hes(9),beta)-dnQ[:,2,None]*gradalpha)/alpha[:,None]
  hnm=dot(m,gradpi-mul(P,mul(I,vec(9))))
  hww=gamma**2*(hnn+2*vrel*hnm+vrel**2*hmm)
  out[key]=np.c_[hl,ha,hl+2*ha,rho,omega+lt,omega,omega+nt,dot(wq,nq),dot(wq,lq),dot(lq,nq),wt,lt,nt,nq[:,2],wq[:,2],hww,hmm,vrel,Q[:,2],pot]
 return out
names=['n320_0_8','n256_0_8','n256_1_8']
def run(name):
 n=int(name[1:].split('_')[0])
 frames=states(name)
 d=np.load(src/'outer.npz');arr=np.load(src/('flow_'+name+'_32_3_0.42.npz'))
 pts=arr['labels'];mask=np.isin(pts[:,0]*100+pts[:,1],d['labels'][:,0]*100+d['labels'][:,1])
 axis=np.arange(.76,1.351,.01)
 store=[]
 for j in range(29):
  pp=arr['frames'][j,mask,:2].tolist()+[(i,0) for i in axis]
  out=compute(frames[j],n,pp)
  store.append(np.stack([out[key] for key in ['x','phi','X','slice']]))
 np.savez_compressed(root/(name+'_stress.npz'),data=store,axis=axis,labels=pts[mask])
if __name__=='__main__':
 for name in names:run(name)
