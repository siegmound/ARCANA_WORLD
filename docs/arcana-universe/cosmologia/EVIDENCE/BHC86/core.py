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
 # Energy in a finite tube, normal to harmonic slices
 grad=d[:,4:8]
 rho=.5*(T+dot(grad).sum(axis=0))+V
 j=-(grad*f[None,12:]).sum(axis=1)
 jr=I[0,0]*j[0]+I[0,1]*j[1];ju=I[1,0]*j[0]+I[1,1]*j[1]
 density=4*np.pi*r*r*A*np.sqrt(det)
 P=parts[7]
 pressure=.5*(T-dot(grad).sum(axis=0))-V
 high=(I[:,:,None]*grad[None]).sum(1)
 work=-al*((P[:,:,None]*high[:,None]*high[None]).sum((0,1,2))+pressure*((P*I).sum((0,1))+2*f[11]))-jr*D(al,0)-ju*D(al,1)
 i=np.searchsorted(r[:,0],.6)+4;o=np.searchsorted(u[0],.3)+4
 def cut(field):
  return CubicSpline(r[:i,0],(density*field)[:i,:o],axis=0)
 def integ(field):
  return 2*CubicSpline(u[0,:o],cut(field).integrate(0,.6)).integrate(0,.3)
 def face(field):return 2*CubicSpline(u[0,:o],cut(field).integrate(0,.6))(.3)
 radial=2*CubicSpline(u[0,:o],cut(al*jr-vr*rho)(.6)).integrate(0,.3)
 return [axis(al),H,M,max(gh),axis(Kmap),axis(Ea),axis(E[1,1]/l),axis(Rnn),integ(rho),face(al*ju),face(-vu*rho),radial,integ(work),np.min(al),axis(x)]
from scipy.integrate import solve_ivp
def process(name):
 n,e,c,fi=map(float,name[1:].split('_'));n=int(n)
 rows=[measure(initial(n,e,c),n,e)]
 for file in sorted(Path('.').glob(name+'_??.npy')):rows.append(measure(np.load(file),n,e))
 a=np.array(rows);t=np.arange(len(a))*.05
 good=np.logical_and.accumulate((a[:,1:4].max(1)<.01)&(a[:,13]>0))
 a=a[good];t=t[good]
 tau=cumulative_simpson(a[:,0],x=t,initial=0)
 tide=CubicSpline(tau,a[:,5:7])
 def fun(t,y):
  A,B,U,V=y;R,S=tide(t)
  return [U,V,-R*A,-S*B]
 A,B,U,V=solve_ivp(fun,[0,tau[-1]],[1,1,0,0],t_eval=tau,rtol=1e-11,atol=1e-13).y
 net=cumulative_simpson(a[:,9:13],x=t,axis=0,initial=0)
 balance=a[:,8]-a[0,8]+net[:,:3].sum(1)-net[:,3]
 np.savetxt(name+'.csv',np.c_[t,tau,a,A,B,U,V,A**3*B,3*U/A+V/B,net,balance],comments='',delimiter=',',header='t,tau,lapse,H,M,GH,Kaxis,Er,Eu,Rnn,energy,Fu,shiftU,Fr,work,almin,x,A,B,dA,dB,volume,theta,Iu,Ishift,Ir,Iwork,error')
 print(name,tau[-1],A[-1],B[-1],balance[-1],flush=True)
if __name__=='__main__':
 for name in sys.argv[1:]:process(name)
