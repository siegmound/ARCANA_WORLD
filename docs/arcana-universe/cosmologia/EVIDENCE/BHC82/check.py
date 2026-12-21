from model import *
def independent(sol,g,lam,k,mass,modes):
 length=np.exp(sol.p[0]);h=sol.p[1]
 n=len(modes)//3
 def rhs(t,u,p):
  x,y,v,w,A,B=sol.sol(t)
  U,X,Y,xx,xy,yy=fields(x,y,g)
  s,q,r,i,j=u;ds=-2*B*s-k/3*(v*q+w*r)
  return length*np.array([ds,i,j,-4*B*i+(xx-p[0]*np.exp(-2*A))*q+xy*r-6*ds*v-4*s*X,
   -4*B*j+(yy-p[0]*np.exp(-2*A))*r+xy*q-6*ds*w-4*s*Y])
 def bc(a,b,p):
  x,y,v,w,A,B=sol.sol(0)
  X=fields(x,y,g)[1]
  return np.array([a[0]-1,a[2],a[3],b[1],b[4],12*h+3*p[0]-k*(w*a[4]+2*w*w-X*a[1])])
 t=np.linspace(0,1,121)
 freq=np.fft.fftfreq(n,1/n)
 Z=np.fft.fft(modes[:,0].reshape(3,n),axis=1)/n
 mat=np.exp(.5j*np.pi*freq[:,None]*t)
 init=np.vstack([(Z@mat).real,((Z[1:]*(.5j*np.pi*freq/length))@mat).real])
 init/=init[0,0]
 test=solve_bvp(rhs,bc,t,init,p=[mass],tol=1e-7,max_nodes=5000)
 assert test.success
 return test.p[0]
