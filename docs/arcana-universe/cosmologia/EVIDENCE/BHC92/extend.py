import evolve as e
from multiprocessing import Pool
def extra(arg):
 N,P,H=arg
 e.k=.01 if H else 0
 out=[]
 for t,s,c in e.run(N,'bias',P,H,end=5):
  if abs(s[1,0]).max()>1 or abs(s[0,1]).max()>1.3 or max(c)>1e-3:break
  out.append((t,s,c))
 t,s,c=zip(*out)
 e.np.savez(f'bias_{P}_{N}_{H}.npz',t=t,s=s,c=c)
if __name__=='__main__':
 with Pool(4) as pool:pool.map(extra,[(n,p,h) for p in (1,1.5,2) for n in (192,384,768) for h in (-.05,0,-.025,.05)])
