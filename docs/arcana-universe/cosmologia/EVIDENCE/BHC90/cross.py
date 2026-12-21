from stress import *
def direct(v,n,pp):
 h,r,u,J,B=grid(n,.2);r=r[:v.shape[1],0];u=np.roll(u[0],n//2);u[:n//2]-=period
 x,y=pp.T
 def fit(tab):return RectBivariateSpline(r,u,np.roll(tab,n//2,axis=1),kx=5,ky=5)
 def ev(i,a=0,b=0):return spl[i].ev(x,y,dx=a,dy=b)
 spl=[fit(tab) for tab in v[2].transpose(2,0,1)]
 mapping=[0,1,2,1,3,4,2,4,5]
 def mat(a,b,t):return np.stack([ev(i+t,a,b) for i in mapping],axis=-1).reshape(-1,3,3)
 g=mat(0,0,0);I=np.linalg.inv(g)
 dg=np.stack([mat(0,0,11),mat(1,0,0),mat(0,1,0)],axis=3)
 C=np.einsum('ijl,ilpq->ijpq',I,.5*(dg+dg.swapaxes(2,3)-dg.transpose(0,3,1,2)))
 grad=np.stack([ev(20),ev(9,1),ev(9,0,1)],axis=1)
 dt2=fit((v[0,:,:,20]-8*v[1,:,:,20]+8*v[3,:,:,20]-v[4,:,:,20])/.6).ev(x,y)
 tr=ev(20,1);tu=ev(20,0,1);ru=ev(9,1,1)
 hess=np.stack([dt2,tr,tu,tr,ev(9,2),ru,tu,ru,ev(9,0,2)],axis=1).reshape(-1,3,3)-np.einsum('il,ilpq->ipq',grad,C)
 norm=np.einsum('ij,ijk,ik->i',grad,I,grad)
 N=np.einsum('ijk,ik->ij',I,grad)/np.sqrt(norm[:,None])
 normal=-I[:,:,0]/np.sqrt(-I[:,0,0,None])
 W=normal-N*np.einsum('ij,ij->i',normal,grad)[:,None]/np.sqrt(norm[:,None])
 W/=np.sqrt(-np.einsum('ij,ijk,ik->i',W,g,W))[:,None]
 return np.einsum('ij,ijk,ik->i',W,hess,W)/norm
for name in names[:2]:
 a=np.load(root/(name+'_stress.npz'))['data'][:,1,:639]
 v=states(name);arr=np.load(src/('flow_'+name+'_32_3_0.42.npz'))
 pts=arr['labels'];labels=np.load(src/'outer.npz')['labels']
 mask=np.isin(pts[:,0]*100+pts[:,1],labels[:,0]*100+labels[:,1])
 out=[]
 for j in range(14,19):
  s=(a[j,:,0]>0)&(a[j,:,1]>0)
  alpha=direct(v[j-2:j+3],v.shape[2],arr['frames'][j,mask,:2][s])
  out.extend(np.c_[np.full(sum(s),j),np.where(s)[0],a[j,s,17],alpha,a[j,s,15]/a[j,s,13]**2])
 out=np.array(out)
 print(name,np.percentile(abs(out[:,3]/out[:,4]-1),[0,50,90,100]),sum(out[:,3]<0))
 np.savetxt(root/(name+'_cross.csv'),out,delimiter=',',header='j,index,v,direct,KG',comments='')
