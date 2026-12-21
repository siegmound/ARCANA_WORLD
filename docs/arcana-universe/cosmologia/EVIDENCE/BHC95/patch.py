from run import *
from scipy.interpolate import RectBivariateSpline
from makepatch import p
import pandas as pd
prev=root.parent/('BHC94' if (root.parent/'BHC94').exists() else 'v94')
def local(job):
 N,radius=job;nf=2*N;e=.6
 name=f'patch{N}_{int(radius*100)}';path=root/name;path.mkdir(exist_ok=True)
 d=pd.read_csv(prev/'core.csv');d=d[(d.eps==e)&(d.N==N)&(d.ext==0)]
 start=int(round(d[d.K>500].t.min()/.05));end=27
 path0=prev/f'g{N}_0'
 raw=np.memmap(path0/'states.bin',mode='r',dtype=float).reshape(-1,N//2,N,22)
 h,r,u,*_=grid(nf,e);r=r[:,0];u=u[0]
 m=sum(r<radius)+4;half=m;n=2*m+1
 R=r[:m];U=np.r_[-u[1:m+1][::-1],u[:m+1]]
 i,j=np.indices((m,n));edge=(i>=m-4)|(j<4)|(j>=n-4)
 _,rc,uc,*_=grid(N,e);rc=rc[:,0];uc=uc[0];b=sum(rc<radius)+12
 xr=np.r_[-rc[:b][::-1],rc[:b]];xu=np.r_[-uc[1:b+1][::-1],uc[:b+1]]
 blocks=[]
 for idx in range(start-2,end+3):
  v=raw[idx-1,:b];v=np.concatenate([v[:,-b:],v[:,:b+1]],axis=1)
  arr=np.empty((m,n,22))
  for l in range(22):
   f=v[:,:,l]
   arr[:,:,l]=RectBivariateSpline(xr,xu,np.vstack([(-1 if l%11 in (1,4) else 1)*f[::-1],f]),kx=5,ky=5)(R,U)
  if idx==start:arr.tofile(path/'input.bin')
  blocks.append(arr[edge])
 W=np.linalg.inv(np.vander(np.arange(-2,4),6,increasing=True))
 with open(path/'edge.bin','wb') as out:
  for i in range(end-start):np.einsum('ij,jkl->ikl',W,np.array(blocks[i:i+6])).tofile(out)
 ns=int(np.ceil(.05/(.22*h*(1-e))))
 proc=subprocess.run([str(root/'patch'),str(n),str(h),str(ns),str(end-start),str(e),str(m),'0',str(nf)],cwd=path)
 assert proc.returncode in (0,3)
 arr=np.memmap(path/'states.bin',dtype=float,mode='r').reshape(-1,m,n,22)
 out=[];d95.W0=weights(R[:4]**2,0)
 for i,v in enumerate([np.fromfile(path/'input.bin').reshape(m,n,22),*arr]):
  w=np.empty((m,nf,22));w[:]=v[:,0:1];w[:,:m+1]=v[:,m:];w[:,-m:]=v[:,:m]
  z=measure(w,nf,e,0);jj=jets(w,R,u)
  out.append([.05*(start+i),nf,*z,*jj])
  print(name,start+i,z[-2],z[4],flush=True)
 a=pd.DataFrame(out,columns='t N H M GH lapse K Weyl Rnn isotropy Hx Hu maxAbsK minLapse minDet res05 res10 res20'.split()+['j'+str(i) for i in range(33)])
 a[['H','M','GH','maxAbsK','minLapse','minDet','res20']]=np.nan
 a.to_csv(name+'.csv',index=False)
if __name__=='__main__':
 subprocess.run(['g++','-std=c++17','-O3','-march=native','patch.cpp','-o','patch'],check=True)
 with ProcessPoolExecutor(4) as pool:list(pool.map(local,[(N,w) for N in (192,256) for w in (.20,.26)]))
