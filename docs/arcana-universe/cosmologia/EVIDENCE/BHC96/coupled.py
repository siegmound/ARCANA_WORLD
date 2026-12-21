from pathlib import Path
import sys,os,subprocess
root=Path(__file__).parent.resolve()
def folder(n):return root.parent/('BHC'+n if (root.parent/('BHC'+n)).exists() else 'v'+n)
sys.path.insert(0,str(folder('95')))
from diag95 import *
import diag95 as d95
root=Path(__file__).parent.resolve()
from scipy.interpolate import RectBivariateSpline
from concurrent.futures import ProcessPoolExecutor
import pandas as pd
os.chdir(root)
def solve96(job):
 N,radius,pen,feedback=job;nf=2*N;e=.6
 name=f'b{N}_{int(radius*100)}_{pen}_{feedback}';path=root/name;path.mkdir(exist_ok=True)
 d=pd.read_csv(folder('94')/'core.csv');d=d[(d.eps==e)&(d.N==N)&(d.ext==0)]
 start=int(round(d[d.K>500].t.min()/.05));end=28
 raw=np.memmap(folder('94')/f'g{N}_0'/'states.bin',mode='r',dtype=float).reshape(-1,N//2,N,22)
 h,r,u,*_=grid(nf,e);r=r[:,0];u=u[0]
 m=sum(r<radius)+4;n=2*m+1
 R=r[:m];U=np.r_[-u[1:m+1][::-1],u[:m+1]]
 i,j=np.indices((m,n));edge=(i>=m-4)|(j<4)|(j>=n-4)
 face=(~edge)&((i==m-5)|(j==4)|(j==n-5))
 hc,rc,uc,*_=grid(N,e);rc=rc[:,0];uc=uc[0];b=sum(rc<radius)+10
 xr=np.r_[-rc[:b][::-1],rc[:b]];xu=np.r_[-uc[1:b+1][::-1],uc[:b+1]]
 def prolong(v):
  v=np.concatenate([v[:b,-b:],v[:b,:b+1]],axis=1)
  arr=np.empty((m,n,22))
  for l in range(22):
   f=v[:,:,l]
   arr[:,:,l]=RectBivariateSpline(xr,xu,np.vstack([(-1 if l%11 in (1,4) else 1)*f[::-1],f]),kx=5,ky=5)(R,U)
  return arr
 def step(a,g,dh,level):
  a.tofile(path/'input.bin');ns=int(np.ceil(.05/(.22*dh*(1-e))))
  cmd=[str(root/g),str(a.shape[1]),str(dh),str(ns),'1',str(e),str(len(a)),'0',str(level),str(.4*pen)]
  p=subprocess.run(cmd,cwd=path)
  if p.returncode==3:return None
  assert p.returncode==0
  return np.fromfile(path/'states.bin').reshape(a.shape)
 def restrict(v,w):
  # fine nodes symmetrically placed around coarse r, aligned in u
  M=(m-10)//2;k=np.arange(M);z=np.arange(-M,M+1)
  full=np.concatenate([w[:3][::-1]*np.array([-1 if l%11 in (1,4) else 1 for l in range(22)]),w])
  a=sum(c*full[2*k[:,None]+idx+3,m+2*z[None,:]] for c,idx in zip(np.array([3,-25,150,150,-25,3])/256,range(-2,4)))
  wt=np.clip((M-np.maximum(k[:,None],abs(z[None,:])))/4,0,1)
  wt=wt*wt*(3-2*wt)
  diff=wt[:,:,None]*(a-v[k[:,None],z])
  v[k[:,None],z]+=feedback*diff
  return abs(diff).max()
 def fineDiag(w):
  tmp=np.empty((m,nf,22));tmp[:]=w[:,0:1];tmp[:,:m+1]=w[:,m:];tmp[:,-m:]=w[:,:m]
  z=measure(tmp,nf,e,0)
  return [z[3],z[4],z[-3],z[-2],z[8],z[9]]
 v=raw[start-1].copy();w=prolong(v);d95.W0=weights(R[:4]**2,0)
 rows=[];saved=[];delta=0
 for t in range(start,end+1):
  vals=fineDiag(w);saved.append(w[:,:,:7].copy())
  rows.append([t*.05,*vals,delta]);print(name,t,vals[3],flush=True)
  if t==end or vals[3]>.2:break
  vp=step(v,'coarse',hc,N)
  if vp is None:break
  a=prolong(v);b1=prolong(vp)
  poly=np.zeros((6,m,n,22));poly[0]=a;poly[1,:,:,:11]=.05*a[:,:,11:]
  diff=b1[:,:,:11]-a[:,:,:11]
  poly[2,:,:,:11]=3*diff-.05*(2*a[:,:,11:]+b1[:,:,11:])
  poly[3,:,:,:11]=-2*diff+.05*(a[:,:,11:]+b1[:,:,11:])
  for L in (1,2):poly[L,:,:,11:]=(L+1)*poly[L+1,:,:,:11]/.05
  poly[:,edge].tofile(path/'edge.bin')
  dr=h*(1-e*np.cos(2*np.pi*(i+.5)*h/period));du=h*(1-e*np.cos(2*np.pi*(j-m)*h/period))
  tgt=[poly[:,face]]
  for ax,dh in [(1,dr),(2,du)]:
   tgt.append((np.roll(poly,-1,ax)-np.roll(poly,1,ax))[:,face]/(2*dh[face,None]))
  np.stack(tgt,axis=2).tofile(path/'target.bin')
  w=step(w,'fine',h,nf)
  if w is None:break
  delta=restrict(vp,w);v=vp
 np.savetxt(name+'.csv',rows,delimiter=',',comments='',header='t,lapse,K,res05,res10,Hx,Hu,correction')
 np.savez_compressed(path/'metric.npz',v=saved,r=R,u=U)
jobs=[(192,.2,1,1),(192,.26,1,1),(192,.2,0,1),(192,.2,0,0),(256,.2,1,1)]
if __name__=='__main__':
 for name in ['coarse','fine']:subprocess.run(['g++','-std=c++17','-O3','-march=native',name+'.cpp','-o',name],check=True)
 with ProcessPoolExecutor(5) as pool:list(pool.map(solve96,jobs))
