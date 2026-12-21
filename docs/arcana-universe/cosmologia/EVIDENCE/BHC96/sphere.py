from shell import *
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
 U=(u+period/2)%period-period/2
 d=np.array(np.broadcast_arrays(r,U))
 m=np.einsum('ijab,jab->iab',I,d);mag=np.sqrt((m*d).sum(0))
 ell=np.array([d[1],-d[0]])
 ell/=np.sqrt(np.einsum('ijab,iab,jab->ab',g,ell,ell))
 hess=np.eye(2)[:,:,None,None]-np.einsum('kijab,kab->ijab',G,d)
 T=2*H+np.einsum('ijab,iab,jab->ab',P,ell,ell)
 J=(2*(m*z).sum(0)+np.einsum('ijab,iab,jab->ab',hess,ell,ell))/mag
 return T+J,T-J
def surface(name):
 os.chdir(folder('88'));n=int(name[1:4]);data=states(name)[:29];h,r,u,*_=grid(n,.2);r=r[:data.shape[1],0];u=u[0]
 rad=np.arange(76,106)*.01;angle=np.linspace(0,np.pi,401)
 x=rad[:,None]*np.sin(angle);y=rad[:,None]*np.cos(angle)
 idx=(u<1.18)|(u>period-1.18);uu=(u[idx]+period/2)%period-period/2;ix=np.argsort(uu)
 out=[]
 for t,s in enumerate(data):
  vals=[]
  for F in measure(s,n,.2,0):
   f=F[:,idx][:,ix];f=np.vstack([f[:6][::-1],f])
   vals.append(RectBivariateSpline(np.r_[-r[:6][::-1],r],uu[ix],f,kx=5,ky=5).ev(x,y))
  for rho,a,b in zip(rad,*vals):
   out.append([t*.05,rho,min(a),max(a),min(b),max(b),min(np.minimum(a,b)),max(np.maximum(a,b)),max(a[::2]),max(b[::2])])
 pd.DataFrame(out,columns='t radius minOut maxOut minIn maxIn anti trap halfOut halfIn'.split()).to_csv(root/(name+'_area.csv'),index=False)
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:list(pool.map(surface,names))
