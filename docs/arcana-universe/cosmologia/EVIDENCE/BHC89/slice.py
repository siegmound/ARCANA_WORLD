from surfaces import *
def trace(name,sub=3,N=32,offset=0):
 n=int(name[1:].split('_')[0]);e=.2
 h,r,u,J,B=grid(n,e);m=2*np.pi/period
 v=states(name);end=len(v)-1
 # degree five cardinal Lagrange weights
 def st(x,off):
  s=x.copy()
  for i in range(6):s-=(s-e*np.sin(m*s)/m-x)/(1-e*np.cos(m*s))
  y=s/h-off;idx=np.floor(y).astype(int)[:,None]+np.arange(-2,4)
  a=y[:,None]-idx
  w=np.ones_like(a);b=np.zeros_like(a)
  for j in range(6):
   den=np.arange(6)-j;den[j]=1
   f=a[:,j,None]/den;f[:,j]=1
   b=b*f+w/den;b[:,j]-=w[:,j];w*=f
  return idx,w,b/((1-e*np.cos(m*s[:,None]))*h)
 def metric(t,x,audit=False):
  i=min(int(t),len(v)-2);z=t-i
  ir,a,da=st(x[:,0],.5);iu,b,db=st(x[:,1],0)
  neg=ir<0
  def get(l):
   o=v[l,np.where(neg,-ir-1,ir)[:,:,None],iu[:,None,:]%n]
   o[:,:,:,[1,4,12,15]]*=np.where(neg,-1,1)[:,:,None,None]
   return o
  q=get(i);p=get(i+1)
  g=(1-z)**2*((1+2*z)*q[:,:,:,:11]+.05*z*q[:,:,:,11:22])+z*z*((3-2*z)*p[:,:,:,:11]+.05*(z-1)*p[:,:,:,11:22])
  out=np.einsum('lijk,li,lj->lk',g,a,b)
  der=np.array([np.einsum('lijk,li,lj->lk',g,da,b),np.einsum('lijk,li,lj->lk',g,a,db)])
  gam=out[:,[3,4,4,5]].reshape(-1,2,2)
  inv=np.linalg.inv(gam)
  bet=(inv@out[:,1:3,None])[:,:,0]
  al=np.sqrt((bet*out[:,1:3]).sum(1)-out[:,0])
  if audit:
   dg=6*z*(1-z)*(p[:,:,:,:11]-q[:,:,:,:11])/.05+(1-z)*(1-3*z)*q[:,:,:,11:]+z*(3*z-2)*p[:,:,:,11:]
   return gam,inv,bet,al,der,out,np.einsum('lijk,li,lj->lk',dg,a,b)
  return gam,inv,bet,al,der[:,:,:7],out[:,6]
 def rhs(t,state):
  x=state[:,:2];p=state[:,2:4]
  g,I,b,a,d,T=metric(t,x)
  P=(I@p[:,:,None])[:,:,0];w=np.sqrt(1+(p*P).sum(1));vel=a[:,None]*P/w[:,None]-b
  l,r=vel.T
  dp=.5*(w/a)[:,None]*np.einsum('ilk,kl->li',d,np.array([np.ones_like(l),2*l,2*r,l*l,2*l*r,r*r,np.zeros_like(l)]))
  return np.c_[vel,dp,a/w]
 radii=np.linspace(.78,1.30,53)
 starts=np.concatenate([radii+step*.001 for step in (0,-2,-1,1,2,0,0)])
 y=np.zeros((len(starts),5));y[:,0]=starts;y[265:318,1]=.001;y[318:,1]=-.001
 frames=[]
 for j in range(28*sub+1):
  t=j/sub;dt=.05/sub;step=1/sub
  if j%sub==0:
   g,I,b,a,_,T=metric(t,y[:,:2])
   rc,rm2,rm1,rp1,rp2=np.split(y[:265,0],5)
   jac=(rm2-8*rm1+8*rp1-rp2)/.012
   J=rc**2*T[:53]*jac*np.sqrt(g[:53,0,0]+y[:53,2]**2)
   angular=rc*np.sqrt(T[:53])
   compact=(y[265:318,1]-y[318:,1])/.002*np.sqrt(g[:53,1,1]+y[:53,3]**2)
   if j==0:J0=J.copy();A0=angular.copy();B0=compact.copy()
   frames.append(np.c_[radii,rc,y[:53,4],J/J0,y[:53,1],angular/A0,compact/B0,J/J0*compact/B0])
  if j==28*sub:break
  k1=rhs(t,y);k2=rhs(t+step/2,y+dt*k1/2);k3=rhs(t+step/2,y+dt*k2/2);k4=rhs(t+step,y+dt*k3)
  y+=dt/6*(k1+2*k2+2*k3+k4)
 np.save(root/f'slice_{name}.npy',np.array(frames))
if __name__=='__main__':
 for name in ['n320_0_8','n256_0_8','n256_1_8']:trace(name,5)
