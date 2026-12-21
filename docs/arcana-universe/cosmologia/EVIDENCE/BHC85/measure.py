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
  gh.append(np.max(abs((gt+(dr+du)/L)[r[:,0]<1.4])))
 w=x+1j*y
 phases=np.angle(np.roll(w,-1,axis=1)/w)
 winding=np.rint(phases.sum(axis=1)/(2*np.pi))
 roots=np.where(np.diff(winding)!=0)[0];zero=np.nan
 if len(roots):
  sp=CubicSpline(r[:,0],x[:,0]);rr=sp.roots(extrapolate=False)
  if len(rr):zero=rr[0]
 grad=.5*dot(d[:,4:8]);kin=.5*f[12:]**2
 X=x*x+y*y
 phase=.5*dot(x*d[:,5]-y*d[:,4])/np.maximum(X,1e-30)
 volume=4*np.pi*r*r*A*np.sqrt(det)*J*B*h*h
 def integral(q):
  edge=period/n*np.arange(len(r)+1);edge-=e*np.sin(edge*2*np.pi/period)*period/(2*np.pi)
  weight=np.clip((.6-edge[:-1])/np.diff(edge),0,1)
  return ((q*volume).sum(axis=1)*weight).sum()
 tidal=max(abs(axis(Ea)),abs(axis(E[1,1]/l)))
 return [axis(al),axis(x),winding[0],winding[np.searchsorted(r[:,0],1.2)],len(roots),zero,H,M,max(gh),C,K,axis(Kmap),tidal,axis(Rnn),integral(phase),integral(grad[:2].sum(0)),integral(kin[:2].sum(0)),integral(kin.sum(0)+grad.sum(0)+V),axis(T),axis(V),al.min()]
def process(name):
 n,e,c,fine=map(float,name[1:].split('_'));n=int(n)
 rows=[measure(initial(n,e,c),n,e)]
 for file in sorted(Path('.').glob(name+'_??.npy')):rows.append(measure(np.load(file),n,e))
 rows=np.array(rows);tau=cumulative_simpson(rows[:,0],dx=.05,initial=0)
 np.savetxt(name+'.csv',np.c_[np.arange(len(rows))*.05,tau,rows],delimiter=',',comments='',header='t,tau,alpha,x,near,outer,changes,zero,H,M,GH,C,K,Kaxis,tide,Rnn,Ephase,EgradXY,EkinXY,Etotal,T,V,almin')
if __name__=='__main__':
 for name in sys.argv[1:]:process(name)
