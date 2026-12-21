from horizon import *
from scipy.optimize import least_squares
def run(n,mode=8):
 path=project97/f'tmp{n}'
 arr=np.memmap(path/'states.bin',mode='r',dtype=float).reshape(-1,n//2,n,22)
 lim=sum(grid(n,.2)[1][:,0]<.95)+6
 chi=(np.arange(mode)+.5)*np.pi/(2*mode)
 fields=[measure(s[:lim],n,.2,0)[0] for s in arr[3:7]]
 def ev(t,c,angle):
  x=t/.0025-4
  b=np.array([-(x-1)*(x-2)*(x-3)/6,x*(x-2)*(x-3)/2,-x*(x-1)*(x-3)/2,x*(x-1)*(x-2)/6])
  return np.einsum('i,ijk->jk',b,np.array([f(c,angle) for f in fields]))
 def func(z):
  t=z[-1];c=z[:mode];v=np.r_[1,z[mode:-1]];eps=1.e-5
  def F(q):return ev(t,q,chi)[0]
  return np.r_[F(c),(F(c+eps*v)-F(c-eps*v))/(2*eps)]
 guess=np.zeros(2*mode);guess[0]=.51;guess[-1]=.0135
 sol=least_squares(func,guess,xtol=1e-11,ftol=1e-12,gtol=1e-11,diff_step=1e-5,max_nfev=60)
 t=sol.x[-1];c=sol.x[:mode];ang=(np.arange(400)+.5)*np.pi/400
 p,m,r,A=ev(t,c,ang)
 # sign of both expansions on a round surface, independently of fold fit
 cut=[]
 for f in fields:
  plus,minus,*_=f(np.array([.51]),ang)
  cut.extend([max(plus),max(minus)])
 return [n,mode,t,c[0],max(abs(p)),max(m),max(abs(sol.fun)),*cut]
if __name__=='__main__':
 os.chdir(project97)
 a=[run(n,m) for n in (256,320) for m in (5,8)]
 pd.DataFrame(a,columns='N modes t radius residual inMax sysErr out10 in10 out12 in12 out15 in15 out17 in17'.split()).to_csv('fold.csv',index=False)
 print(np.array(a)[:,:7])
