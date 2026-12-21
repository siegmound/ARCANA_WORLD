from horizon import *
import subprocess
from scipy.optimize import brentq
def early(n):
 os.chdir(project97);path=project97/f'tmp{n}';path.mkdir(exist_ok=True)
 e=.2;h,r,u,*_=grid(n,e)
 v=initial(n,e,8);v.tofile(path/'input.bin')
 ns=int(np.ceil(.0025/(.22*h*(1-e))))
 subprocess.run([str(project97/'early'),str(n),str(h),str(ns),'20',str(e),str(n//2),'0'],cwd=path,check=True)
 raw=np.memmap(path/'states.bin',mode='r',dtype=float).reshape(-1,n//2,n,22)
 os.chdir(folder('88'));old=states('n%d_0_8'%n);lim=old.shape[1]
 out=[];energy=[]
 for t,s in [(.0025*i,w[:lim]) for i,w in enumerate([v,*raw])]+[(j*.05,old[j]) for j in range(2,9)]:
  ev,row=measure(s,n,e,0);energy.append([t,*row])
  ang=(np.arange(401)+.5)*np.pi/401
  radii=np.linspace(.12,1.,177)
  vals=np.array([ev(np.array([R]),np.array([.78]))[0][0] for R in radii])
  idx=np.flatnonzero(vals[1:]*vals[:-1]<0)
  if not len(idx):
   out.append([t,0,radii[vals.argmin()],vals.min(),*([np.nan]*8)]);continue
  for i in idx:
   c=np.zeros(10);c[0]=(radii[i]+radii[i+1])/2
   sol=root(lambda h:ev(h,(np.arange(10)+.5)*np.pi/20)[0],c,tol=1e-10)
   assert max(abs(sol.fun))<1e-7
   p,m,r,A=ev(sol.x,ang);neg=ev(sol.x,ang,-.002)[0];pos=ev(sol.x,ang,.002)[0]
   out.append([t,np.sign(vals[i+1]),radii[vals.argmin()],vals.min(),r.min(),r.max(),np.pi*A.mean(),abs(p).max(),m.max(),neg.max(),pos.min(),sol.x[0]])
 pd.DataFrame(out,columns='t branch guess minGuess lo hi area residual inMax innerMax outerMin meanR'.split()).to_csv(project97/f'birth{n}.csv',index=False)
if __name__=='__main__':
 os.chdir(project97)
 code=(folder('88')/'gh.cpp').read_text();assert 'dt=.05/ns' in code
 (project97/'early.cpp').write_text(code.replace('dt=.05/ns','dt=.0025/ns'))
 subprocess.run(['g++','-std=c++17','-O3','-march=native','early.cpp','-o','early'],check=True)
 with ProcessPoolExecutor(2) as pool:list(pool.map(early,[256,320]))
