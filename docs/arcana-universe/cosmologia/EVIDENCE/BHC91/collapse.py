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
 mask=(r<1.46);um=abs(u)<3.3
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
  out[key]=np.c_[mag,dn,mag**2-dn**2,vrel,hl,ha,hl+2*ha,K,dot(m,z),-beta+alpha[:,None]*vrel[:,None]*m,alpha/gamma,ev(7),ev(8),ev(9)]
 return np.array(p),tags,out
def measure(v,n,e):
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
 H,M,C,K,_,_,_,_,_,_,_,_,_=diag.diagnostic(parts)
 Cmap,Kmap,E,Ea,T,V,Rnn=diag.maps
 def axis(q):return (q[0,0]*9-q[1,0])/8
 def dot(s):return I[0,0]*s[0]**2+2*I[0,1]*s[0]*s[1]+I[1,1]*s[1]**2
 # harmonic divergence of the inverse metric density
 L=al*np.sqrt(det)*A
 gi=np.array([[-1/al**2,vr/al**2,vu/al**2],[vr/al**2,I[0,0]-vr**2/al**2,I[0,1]-vr*vu/al**2],[vu/al**2,I[0,1]-vr*vu/al**2,I[1,1]-vu**2/al**2]])
 dtg=np.array([[a[11],a[12],a[13]],[a[12],a[14],a[15]],[a[13],a[15],a[16]]])
 logdt=.5*(gi*dtg).sum((0,1))+a[17]/A
 gh=[]
 for i in range(3):
  dr=D(L*gi[1,i],0,i!=1)+2*L*(gi[1,i]-(1/A if i==1 else 0))/r
  du=D(L*gi[2,i],1)
  gt=gi[0,i]*logdt-sum(gi[0,j]*dtg[j,k]*gi[k,i] for j in range(3) for k in range(3))
  gh.append(abs(gt+(dr+du)/L))
 viol=np.concatenate((diag.violations,[np.max(gh,axis=0)]))
 sel=(r[:,0]>=.75)&(r[:,0]<=1.38)
 return viol[:,sel,:].max(axis=(1,2))
def analyze(name):
 n=int(name[1:].split('_')[0])
 frames=states(name);h,r,u,*_=grid(n,.2);r=r[:frames.shape[1],0];u=u[0]
 rows=[]
 for j,v in enumerate(frames[:29]):
  res=measure(v,n,.2)
  pts=[]
  for r0 in np.linspace(.8,1.30,11):
   vals=CubicSpline(r,v[:,:,7])(r0);s=CubicSpline(u,vals)
   rr=s.roots(extrapolate=False)
   pos=rr[(rr>0)&(rr<period/2)]
   for val in pos:pts.append((r0,val))
  if not pts:raise RuntimeError('No wall')
  assert max(abs(p[1]) for p in pts)<3.1
  points,tags,z=compute(v,n,pts)
  for p,y in zip(points,z['x']):
   rows.append([j*.05,*p,*res,*y])
 np.savetxt(root/(name+'_wall.csv'),rows,delimiter=',',comments='',header='t,r,u,H,M,GH,grad,dn,norm2,v,L,ang,theta,Kl,Ka,dr,du,dTau,x,y,phi')
 a=np.array(rows)
 print(name,len(a),a[:,3:6].max(0),a[:,2].min(),a[:,2].max(),a[:,8].min(),np.sum(a[:,12]>1e-8),np.sum(np.minimum(a[:,10],a[:,11])>1e-8),flush=True)
if __name__=='__main__':
 for name in ['n320_0_8','n256_0_8','n256_1_8']:analyze(name)
