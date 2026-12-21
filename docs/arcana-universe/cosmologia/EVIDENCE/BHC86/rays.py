from solve import *
from scipy.integrate import cumulative_simpson
def trace(name,sub=5,angles=80,tstart=3):
 n,e,c,fi=map(float,name[1:].split('_'));n=int(n)
 h,r,u,J,B=grid(n,e);m=2*np.pi/period
 d=np.genfromtxt(name+'.csv',names=True,delimiter=',');end=len(d)-1
 v=np.array([np.load(f'{name}_{i:02}.npy')[:np.searchsorted(r[:,0],1.1)+5,:,:] for i in range(tstart,end+1)])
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
 def metric(t,x):
  i=min(int(t),len(v)-2);z=t-i
  ir,a,da=st(x[:,0],.5);iu,b,db=st(x[:,1],0)
  neg=ir<0
  def get(l):
   o=v[l,np.where(neg,-ir-1,ir)[:,:,None],iu[:,None,:]%n]
   o[:,:,:,[1,4,12,15]]*=np.where(neg,-1,1)[:,:,None,None]
   return o
  q=get(i);p=get(i+1)
  g=(1-z)**2*((1+2*z)*q[:,:,:,:7]+.05*z*q[:,:,:,11:18])+z*z*((3-2*z)*p[:,:,:,:7]+.05*(z-1)*p[:,:,:,11:18])
  out=np.einsum('lijk,li,lj->lk',g,a,b)
  der=np.array([np.einsum('lijk,li,lj->lk',g,da,b),np.einsum('lijk,li,lj->lk',g,a,db)])
  gam=out[:,[3,4,4,5]].reshape(-1,2,2)
  inv=np.linalg.inv(gam)
  bet=(inv@out[:,1:3,None])[:,:,0]
  al=np.sqrt((bet*out[:,1:3]).sum(1)-out[:,0])
  return gam,inv,bet,al,der,out[:,6]
 def rhs(t,state):
  x=state[:,:2];p=state[:,2:4]
  g,I,b,a,d,T=metric(t,x)
  P=(I@p[:,:,None])[:,:,0];w=np.sqrt((p*P).sum(1));vel=a[:,None]*P/w[:,None]-b
  l,r=vel.T
  dp=.5*(w/a)[:,None]*np.einsum('ilk,kl->li',d,np.array([np.ones_like(l),2*l,2*r,l*l,2*l*r,r*r,np.zeros_like(l)]))
  return np.c_[vel,dp,a/w]
 angle=(np.arange(angles)+.5)*np.pi/angles
 dirs=np.c_[np.sin(angle),np.cos(angle)]
 x=.51*dirs
 g,I,b,a,_,T=metric(0,x)
 normal=dirs/np.sqrt((dirs*(I@dirs[:,:,None])[:,:,0]).sum(1))[:,None]
 out=[]
 for sign in [1,-1]:
  y=np.c_[x,sign*normal,np.zeros(angles)]
  rows=[]
  for j in range((end-tstart)*sub+1):
   t=j/sub;dt=.05/sub;step=1/sub
   k1=rhs(t,y)
   g,I,b,a,_,T=metric(t,y[:,:2])
   tangent=np.gradient(y[:,:2],np.pi/angles,axis=0,edge_order=2)
   s=np.sqrt((tangent*(g@tangent[:,:,None])[:,:,0]).sum(1))
   area=(y[:,0]**2*T)*s
   speed=k1[:,:2]+b
   err=abs((speed*(g@speed[:,:,None])[:,:,0]).sum(1)-a*a)
   rows.append(np.c_[y,area,err])
   if j==(end-tstart)*sub:break
   k2=rhs(t+step/2,y+dt*k1/2);k3=rhs(t+step/2,y+dt*k2/2);k4=rhs(t+step,y+dt*k3)
   y=y+dt/6*(k1+2*k2+2*k3+k4)
  rows=np.array(rows)
  area=rows[:,:,5];rel=area/area[0]
  diff=lambda x:np.gradient(x,axis=0,edge_order=2)
  theta=diff(np.log(rel))/diff(rows[:,:,4])
  for j in range(0,len(rows),sub):
   out.append([sign,.05*(tstart+j/sub),theta[j].min(),theta[j].max(),rel[j].min(),rel[j].max(),area[j].sum()/area[0].sum(),rows[j,:,4].min(),rows[j,:,4].max(),rows[j,:,6].max()])
  print(n,sub,sign,np.array([theta[0].max(),theta[-1].max(),rel[-1].max(),rows[:,:,6].max()]))
 np.savetxt(f'rays_{name}_{sub}.csv',out,delimiter=',',comments='',header='sign,t,thetaMin,thetaMax,minRatio,maxRatio,areaRatio,lambdaMin,lambdaMax,nullResidual')
if __name__=='__main__':
 for name in sys.argv[1:]:
  trace(name);trace(name,10,160)
