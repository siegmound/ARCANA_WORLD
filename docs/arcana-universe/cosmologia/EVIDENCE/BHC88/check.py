from solve import *
import diag,csv
from scipy.integrate import cumulative_simpson
from scipy.interpolate import CubicSpline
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
 mask=(r<1.4)&(u<1.4)&(r>.25)&(u>.25)
 speed=np.hypot(vr,vu)+al*np.sqrt(.5*(I[0,0]+I[1,1]+np.hypot(I[0,0]-I[1,1],2*I[0,1])))
 Z=np.where(u>period/2,u-period,u);R=np.hypot(r,Z);nr=r/R;nu=Z/R
 out=-vr*nr-vu*nu+al*np.sqrt(I[0,0]*nr**2+2*I[0,1]*nr*nu+I[1,1]*nu**2)
 extras=[]
 for low in [.6,.75,.9,1.05]:
  domain=(r<1.38)&(abs(Z)<1.38)&(R>=low)
  extras.extend(viol[:,domain].max(1))
  extras.append(out[abs(R-low)<.018].max())
 return np.r_[viol[:,r[:,0]<1.4].max((1,2)),viol[:,mask].max(1),speed[mask].max(),axis(al),axis(Kmap),np.max(abs(Kmap[mask])),extras]
def states(name):
 n,ext,c=map(float,name[1:].split('_')[:3]);n=int(n);m=n//2+int(ext*n//8)
 num=Path(name+'/states.bin').stat().st_size//(176*n*m)
 arr=np.memmap(name+'/states.bin',dtype=float,mode='r',shape=(num,m,n,22))
 lim=np.count_nonzero(grid(n,.2)[1]<1.4)+7
 if len(name.split('_'))==4:
  old=np.memmap(name.rsplit('_',1)[0]+'/states.bin',dtype=float,mode='r',shape=(18,m,n,22))
  return np.concatenate([initial(n,.2,c)[None,:lim],old[:,:lim],arr[:,:lim]])
 return np.concatenate([initial(n,.2,c)[None,:lim],arr[:,:lim]])
def process(name):
 v=states(name);n=v.shape[2];a=np.array([measure(s,n,.2) for s in v])
 np.savetxt(name+'.csv',np.c_[np.arange(len(v))*.05,a],delimiter=',',header='t,H,M,GH,hper,mper,ghper,speed,lapse,K0,Kper,'+','.join(s+str(i) for i in range(4) for s in ('h','m','gh','cone')),comments='')
 print(name,len(v),a[-1,:7])
if __name__=='__main__':
 for name in sys.argv[1:]:process(name)
