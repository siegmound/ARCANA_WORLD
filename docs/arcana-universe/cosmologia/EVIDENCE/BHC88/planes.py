from scipy.interpolate import CubicSpline
from view import *
def rates(a,j):
 q=a[:j+1,:,2]
 def D(v):return np.array([CubicSpline(t,z)(t[-1],1) for t,z in zip(q.T,v.swapaxes(0,1))])
 G=a[:j+1,:,14:][:,:,[0,1,1,2]].reshape(*q.shape,2,2)
 L=np.linalg.inv(np.linalg.cholesky(G[-1]));B=.5*D(G)
 ev=np.linalg.eigvalsh(L@B@L.swapaxes(-1,-2));h=D(np.log(a[:j+1,:,10]))
 total=ev.sum(1)+2*h
 # meridional preimage of projected compact coordinate vector
 r=a[j,:,0].reshape(32,32)
 v,u=np.gradient(r,.84/32,edge_order=2)
 p=np.stack([u.ravel(),-v.ravel()],axis=1)
 proj=lambda mat:np.einsum('ij,ijk,ik->i',p,mat,p)
 return np.c_[total-np.minimum(ev[:,0],h),total-proj(B)/proj(G[-1]),total,ev,h]
x,a=load('n320_0_8');_,b=load('n256_0_8')
for label,j in [('original',25),('outer',28)]:
 d=np.load(label+'.npz');mask=np.isin(x[:,0]*100+x[:,1],d['labels'][:,0]*100+d['labels'][:,1])
 r=rates(a,j)[mask];s=rates(b,j)[mask]
 print(label,np.sum(r>0,axis=0),r.max(0),abs(r-s).max(0),((r[:,0]>0)&(s[:,0]>0)).sum())
 np.savetxt(label+'_planes.csv',np.c_[x[mask],r,s],delimiter=',',header='r0,u0,best320,perp320,theta320,min320,max320,angular320,best256,perp256,theta256,min256,max256,angular256',comments='')
 p=a[j,mask,9];q=b[j,mask,9]
 assert np.all(np.minimum(p,q)>np.maximum(1e-5,10*abs(p-q)))
 assert max(r[:,1])<0 and max(s[:,1])<0
 assert ((r[:,0]>0)&(s[:,0]>0)).sum()==(0 if label=='original' else 130)
