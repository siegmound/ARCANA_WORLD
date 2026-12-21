from stress import *
# x, phi, squared modulus. All positive events are followed, none discarded for speed alone.
keys=['x','phi','X'];idx=[0,2,3]
def fields(v,n):
 h,r,u,J,B=grid(n,.2);r=r[:len(v),0];u=np.roll(u[0],n//2);u[:n//2]-=period
 v=np.roll(v,n//2,axis=1)
 mask=(r<1.46);um=abs(u)<1.53
 return [RectBivariateSpline(r[mask],u[um],q[mask][:,um],kx=5,ky=5) for q in v.transpose(2,0,1)]
def velo(l,r,z,pos,k):
 x,y=pos.T
 def jet(i,a=0,b=0):
  return np.stack([s.ev(x,y,dx=a,dy=b) for s in (l[i],r[i],l[i+11],r[i+11])])
 def ev(i,a=0,b=0):
  u,v,w,t=jet(i,a,b)
  return (1-z)**2*((1+2*z)*u+.05*z*w)+z*z*((3-2*z)*v+.05*(z-1)*t)
 def dt(i):
  u,v,w,t=jet(i)
  return 6*z*(1-z)*(v-u)/.05+(1-z)*(1-3*z)*w+z*(3*z-2)*t
 b,c,g,f,h=[ev(i) for i in range(1,6)]
 det=g*h-f*f;br=(b*h-c*f)/det;bu=(c*g-b*f)/det
 al=np.sqrt(b*br+c*bu-ev(0))
 def diff(fn):
  return np.choose(k,[fn(7),fn(9),ev(7)*fn(7)+ev(8)*fn(8)])
 dx=diff(lambda i:ev(i,1,0));dy=diff(lambda i:ev(i,0,1))
 mr=(h*dx-f*dy)/det;mu=(g*dy-f*dx)/det
 norm=np.sqrt(np.maximum(dx*mr+dy*mu,1e-30))
 speed=-(diff(dt)-br*dx-bu*dy)/(al*norm)
 ok=(np.abs(speed)<1)&(norm>1e-10)
 return np.where(ok[:,None],np.c_[-br+al*speed*mr/norm,-bu+al*speed*mu/norm,al*np.sqrt(np.maximum(0,1-speed**2))],0),ok
def run(name,sub):
 n=int(name[1:].split('_')[0])
 frames=states(name)
 arr=np.load(src/('flow_'+name+'_32_3_0.42.npz'));pts=arr['labels']
 labels=np.load(src/'outer.npz')['labels']
 mask=np.isin(pts[:,0]*100+pts[:,1],labels[:,0]*100+labels[:,1])
 P=arr['frames'][:,mask,:2]
 A=np.load(root/(name+'_stress.npz'))['data'][:,1,:639]
 starts,ix=np.where((A[:,:,0]>0)&(A[:,:,1]>0))
 pos=np.c_[P[starts,ix],np.zeros(len(ix))]
 k=np.ones(len(ix),int);live=np.ones(len(ix),bool)
 R=fields(frames[starts.min()],n)
 rows=[]
 for j in range(starts.min(),29):
  ids=np.flatnonzero((starts<=j)&live)
  if not len(ids):break
  p=pos[ids,:2]
  z=compute(frames[j],n,p.tolist())['phi']
  keep=(z[:,0]>0)&(z[:,1]>0)
  for m,row in zip(ids[keep],z[keep]):
   rows.append([starts[m],ix[m],j,pos[m,2],row[18],row[17],row[13],row[15]/row[13]**2,row[10]/row[3],row[11]/row[3],row[7]/row[3]])
  live[ids[~keep]]=False
  if j==28:break
  L=R;R=fields(frames[j+1],n)
  for step in range(sub):
   ids=np.flatnonzero((starts<=j)&live)
   if not len(ids):break
   dt=.05/sub;z=step/sub;w=pos[ids]
   rhs=lambda t,y:velo(L,R,t,y[:,:2],k[ids])
   a,o=rhs(z,w);b,p=rhs(z+.5/sub,w+dt*a/2);c,q=rhs(z+.5/sub,w+dt*b/2);d,r=rhs(z+1/sub,w+dt*c)
   fine=o&p&q&r
   live[ids[~fine]]=False
   pos[ids]+=dt*(a+2*b+2*c+d)/6
   X,Y=pos[ids,:2].T
   inside=(X>.12)&(X<1.35)&(abs(Y)<1.35)&(np.hypot(X,Y)>(.6 if j<25 else .75))
   live[ids[~inside]]=False
 np.savetxt(root/f'force_{name}_{sub}.csv',rows,delimiter=',',header='start,index,j,tau,phi,v,Nphi,alphaReq,deficit,anisotropy,flux',comments='')
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(3) as pool:list(pool.map(run,['n320_0_8','n256_0_8','n320_0_8'],[2,2,4]))
