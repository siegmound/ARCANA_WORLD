import sys
from pathlib import Path
folder=Path(__file__).parent.resolve()
parent=folder.parent/("BHC86" if (folder.parent/"BHC86").exists() else "v86")
sys.path.insert(0,str(parent))
from solve import *
os.chdir(folder)
from scipy.integrate import cumulative_simpson
def trace(name,sub=3,N=24,tstart=0):
 n,e,c,fi=map(float,name[1:].split('_'));n=int(n)
 h,r,u,J,B=grid(n,e);m=2*np.pi/period
 d=np.genfromtxt(parent/(name+'.csv'),names=True,delimiter=',');end=min(len(d)-1,19)
 v=np.array([(np.load(parent/f'{name}_{i:02}.npy') if i else initial(n,e,c))[:np.searchsorted(r[:,0],1.39)+5,:,:] for i in range(tstart,end+1)])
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
 # cell-centered labels, 4th order centered differences
 dx=.84/N
 rr,uu=np.meshgrid((np.arange(-2,N+2)+.5)*dx,(np.arange(-2,N+2)+.5)*dx,indexing='ij')
 x=np.c_[rr.ravel(),uu.ravel()]
 y=np.c_[x,np.zeros((len(x),3))]
 def interior(w):return w.reshape(rr.shape+w.shape[1:])[2:-2,2:-2].reshape((-1,)+w.shape[1:])
 def derivative(w,l):
  f=w.reshape(rr.shape+(2,))
  return interior(((np.roll(f,2,l)-8*np.roll(f,1,l)+8*np.roll(f,-1,l)-np.roll(f,-2,l))/(12*dx)).reshape(-1,2))
 frames=[]
 for j in range(end*sub+1):
  t=j/sub;dt=.05/sub;step=1/sub
  if j%sub==0:
   Y=interior(y);r0=Y[:,0]
   g,I,b,a,D,F,Ft=metric(t,Y[:,:2],True)
   P=Y[:,2:4];V=(I@P[:,:,None])[:,:,0];w=np.sqrt(1+(P*V).sum(1))
   gram=g+P[:,:,None]*P[:,None,:]
   jac=np.stack([derivative(y[:,:2],l) for l in range(2)],axis=2)
   G=jac.transpose(0,2,1)@gram@jac
   area=r0*r0*F[:,6]
   j3=area*np.sqrt(G[:,0,0]);j4=area*np.sqrt(np.linalg.det(G))
   if j==0:J3=j3;J4=j4
   R=np.sqrt(area);ds=.5*r0[:,None]*D[:,:,6].T/np.sqrt(F[:,6,None]);ds[:,0]+=np.sqrt(F[:,6])
   normal=(.5*r0*Ft[:,6]/np.sqrt(F[:,6])-(b*ds).sum(1))/a
   cone=np.sqrt(np.einsum('ij,ijk,ik->i',ds,I,ds))
   grad=D[:,:,7:10].transpose(1,0,2)
   dn=(Ft[:,7:10]-np.einsum('ij,ijk->ik',b,grad))/a[:,None]
   dq=w[:,None]*dn+np.einsum('ij,ijk->ik',V,grad)
   X=(F[:,7:9]**2).sum(1)
   pot=X*(9+X*(8*X-16.5))+.5*F[:,8]**2+(1+.25*X)*F[:,9]**2-2
   ric=.01*((dq*dq).sum(1)-2*pot/3)
   L=np.linalg.cholesky(g)
   spatial=np.linalg.solve(L,grad)
   sv=np.linalg.svd(np.concatenate([dn[:,None,:],spatial],1),compute_uv=False)
   frames.append(np.c_[Y[:,:2],Y[:,4],j3/J3,j4/J4,ric,normal-cone,normal+cone,sv[:,1]/sv[:,0],sv[:,2]/sv[:,0],R,np.linalg.det(jac)])
  if j==end*sub:break
  k1=rhs(t,y);k2=rhs(t+step/2,y+dt*k1/2);k3=rhs(t+step/2,y+dt*k2/2);k4=rhs(t+step,y+dt*k3)
  y+=dt/6*(k1+2*k2+2*k3+k4)
 np.savez_compressed(f'flow_{name}_{N}_{sub}.npz',frames=np.array(frames),labels=interior(x))
 print(name,N,len(frames),flush=True)
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 jobs=[('g320_0.35_8_1',4,32),('g320_0.35_8_1',6,48),('g256_0.55_8_1',4,32),('g256_0.55_8_1',2,16),('g192_0.35_7.6_1',3,20),('g192_0.35_8.4_1',3,20)]
 with ProcessPoolExecutor(4) as pool:list(pool.map(trace,*zip(*jobs)))
