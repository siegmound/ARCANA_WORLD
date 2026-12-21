from diag95 import *
import diag95 as d95
from scipy.ndimage import map_coordinates
from concurrent.futures import ProcessPoolExecutor
def refine(v,n):
 m=len(v)*2
 # exact reflections on the doubled radial grid, periodic fifth dimension
 a=np.arange(n//2);b=np.arange(n)
 xy=np.array(np.broadcast_arrays(((a+.5)*m/n-.5)[:,None],(b*m/n)[None,:]))
 w=np.empty((n//2,n,22))
 for j in range(22):
  f=v[:,:,j];ff=np.vstack([f,(-1 if j%11 in (1,4) else 1)*f[::-1]])
  w[:,:,j]=map_coordinates(ff,xy,order=5,mode='grid-wrap')
 return w
def sample(v,n,e,amp):
 _,r,u,*_=grid(n,e);r=r[:,0];lim=sum(r<.45)+5
 d95.W0=weights(r[:4]**2,0)
 return np.array(measure(v[:lim],n,e,amp)),jets(v,r,u[0])
def run(arg):
 name,n,amp,cap=arg;e=.6
 path=root/name;path.mkdir(exist_ok=True)
 v=initial(n,e,8);out=[];events=[]
 _,r,u,*_=grid(n,e);omega=2*np.pi/period
 v[:,:,11]=2*amp*np.exp(-r*r-2*(1-np.cos(omega*u))/omega**2)
 for i in range(35):
  m,j=sample(v,n,e,amp)
  if n<cap and (max(m[:3])>5e-4 or m[4]>100*(n/128)**4):
   nextn=min(n+64,cap)
   w=refine(v,nextn);mn,jn=sample(w,nextn,e,amp)
   events.append([i*.05,n,nextn,max(m[:3]),max(mn[:3]),m[4],mn[4]])
   v,n,m,j=w,nextn,mn,jn
  out.append([i*.05,n,*m,*j])
  print(name,i,n,'%.2g %.2g %.2g %.3g'%(max(m[:3]),m[-2],m[3],m[4]),flush=True)
  if max(m[:3])>2 or i==34:break
  h=period/n;ns=int(np.ceil(.05/(.22*h*(1-e))))
  v.tofile(path/'input.bin')
  p=subprocess.run([str(root/'gh95'),str(n),str(h),str(ns),'1',str(e),str(n//2),str(amp)],cwd=path)
  if p.returncode==3:break
  if p.returncode:raise RuntimeError
  v=np.fromfile(path/'states.bin').reshape(n//2,n,22)
 np.savetxt(name+'.csv',out,delimiter=',',comments='',header='t,N,H,M,GH,lapse,K,Weyl,Rnn,isotropy,Hx,Hu,maxAbsK,minLapse,minDet,res05,res10,res20,'+','.join('j'+str(i) for i in range(len(j))))
 if events:np.savetxt(name+'_events.csv',events,delimiter=',',comments='',header='t,Nold,Nnew,resOld,resNew,Kold,Knew')
if __name__=='__main__':
 subprocess.run(['g++','-std=c++17','-O3','-march=native','gh95.cpp','-o','gh95'],check=True)
 with ProcessPoolExecutor(5) as pool:
  list(pool.map(run,[('alt128',128,-.5,128),('alt192',192,-.5,192),('alt256',256,-.5,256),('harmAMR',128,0,256),('altAMR',128,-.5,256)]))
