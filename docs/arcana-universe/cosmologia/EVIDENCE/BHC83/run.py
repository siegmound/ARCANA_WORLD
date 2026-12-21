import os
for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
from interior import *
import csv,concurrent.futures as cf
cases=[(12,1),(.01,1),(.01,10)]
params=[(1,0,0),(.9,0,0),(1.1,0,0),(1,-.1,0),(1,.1,0),(1,0,.1),(.9,-.1,.1),(1.1,.1,.1),(.9,.1,.1),(1.1,-.1,.1)]
jobs=[(k,rh,n,b,p,a,target,0.,1.,1.) for k,rh in cases for b,p,a in params for target,n in [(.1,65),(.1,129),(.03,129),(.01,129)]]
jobs+=[(k,rh,257,b,p,a,.01,0.,1.,2.) for k,rh in cases for b,p,a in params[::2]+[params[7]]]
def run(job):
 i,args=job
 k,rh,n,b,p,a,target,shift,speed,fine=args
 name=f'case{i:03d}.csv'
 d=evolve(k,rh,n,b,p,a,target,name,shift,speed,fine)
 if d is None:
  Path(name).unlink(missing_ok=True);return [i,*args,'no_real_data']+['']*21
 x=d[-1]
 return [i,*args,'reached' if x[1]<target+1.e-6 else 'end',len(d),x[21],x[1],x[2],x[3],min(d[:,3]),max(d[:,3]),x[4],max(d[:,5]),max(d[:,6]),min(d[:,7]),max(abs(d[:,8]-1)),x[9],x[9]/d[0,9],max(d[:,11]),max(d[:,12]),d[0,17],x[17],max(d[:,19]),max(abs(d[:,22])),max(abs(d[:,23]))]
def execute(jobs,start,path):
 with cf.ProcessPoolExecutor(4) as pool,open(path,'w') as stream:
  w=csv.writer(stream);w.writerow('id k rh n b p amp target shift speed fine status samples tau rmin rmax circle minCircle maxCircle area maxH maxV minQ windingErr Kmax amplification Ham Mom Ji Jf maxTheta balI balJ'.split())
  for r in pool.map(run,enumerate(jobs,start)):w.writerow(r);stream.flush()
if __name__=='__main__':execute(jobs,0,'runs.csv')
