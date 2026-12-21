from runs94 import *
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
 def axis(q):return W0@q[:4,0]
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
 Z=np.minimum(u,period-u);mask=(r*r+Z*Z<.30**2)
 return [*viol[:,mask].max(1),axis(al),axis(Kmap),axis(Cmap),axis(Rnn),abs(axis(g)/axis(A)-1),axis(f[11]),axis(f[10])/axis(l),np.max(abs(Kmap[mask])),al[mask].min(),det[mask].min(),*[np.max(viol[:,r*r+Z*Z<cut*cut]) for cut in (.05,.1,.2)]]
def weights(r,p):
 x=r/r[-1];w=np.linalg.inv(np.vander(x,len(x),increasing=True))[p]
 return w*(2 if p==2 else 1)/r[-1]**p
def frames(n,ext,e):
 path=root/f'g{n}_{ext}' if e==.6 else src/f'n{n}_{ext}_8'
 m=n//2+(ext==1)*n//8
 def load(name):
  f=path/(name+'.bin');num=f.stat().st_size//(176*n*m)
  return np.memmap(f,mode='r',dtype=float,shape=(num,m,n,22))
 return [load('input')[0],*load('states')]
def jets(s,r,u):
 # local Taylor coefficients in Cartesian coordinates at r=u=0
 h=r[:4];z=u[:5]
 ev=lambda F:W0@F[:4]
 rr=lambda F:2*weights(h*h,1)@F[:4]
 du=lambda F:weights(z[1:]**2,0)@(F[1:5]/z[1:])
 uu=lambda F:2*weights(z*z,1)@F[:5]
 dr=lambda F:W0@(F[:4]/h)
 q=s[:4,:5].transpose(2,0,1)
 return [*ev(q[:, :,0].T),dr(q[1,:,0]),du(ev(q[2])),dr(q[12,:,0]),du(ev(q[13])),rr(q[0,:,0]),uu(ev(q[0])),rr(q[3,:,0]),rr(q[6,:,0]),du(W0@(q[4]/h[:,None])),uu(ev(q[3])),rr(q[5,:,0])]
def direct(y,dt):
 T,_,_,G,_,U=y[:6];Tt,Gt,Ut=y[11],y[14],y[16]
 br,cu,brt,cut,Trr,Tuu,Grr,Arr,gru,Guu,Urr=y[22:]
 X=br-Gt/2;Y=cu-Ut/2
 tx=(brt-(Trr+dt[14])/2+Gt**2/(4*G)-Tt*X/(2*T))/(-T*G)
 tu=(cut-(Tuu+dt[16])/2+Ut**2/(4*U)-Tt*Y/(2*T))/(-T*U)
 xx=((Grr-Arr)/2-Arr-X*X/T)/G**2
 xu=(gru-(Guu+Urr)/2-X*Y/T)/(G*U)
 return [tx,tu,xx,xu,4*(3*tx**2+tu**2+3*xx**2+3*xu**2)]
def process(job):
 global W0
 n,ext,e=job
 h,r,u,*_=grid(n,e);r=r[:,0];u=u[0];W0=weights(r[:4]**2,0)
 states=frames(*job);lim=sum(r<.45)+5
 J=np.array([jets(s,r,u) for s in states]);times=(.025 if ext==2 else .05)*np.arange(len(J))
 out=[]
 for i,s in enumerate(states):
  lo=max(0,min(i-3,len(J)-7));sl=slice(lo,lo+7)
  delta=times[sl]-times[i]
  dt=np.linalg.solve(np.vander(delta,7,increasing=True),J[sl])[1]
  out.append([n,ext,e,times[i],*measure(s[:lim],n,e),*direct(J[i],dt)])
 return out
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(3) as pool:
  rows=pool.map(process,jobs+[(192,2,.6),(320,0,.2),(256,0,.2)])
 np.savetxt('core.csv',np.vstack(list(rows)),delimiter=',',comments='',header='N,ext,eps,t,H,M,GH,lapse,K,Weyl,Rnn,isotropy,Hx,Hu,maxAbsK,minLapse,minDet,res05,res10,res20,tx,tu,xx,xu,Kdirect')
