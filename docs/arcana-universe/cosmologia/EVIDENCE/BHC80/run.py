import os,csv,subprocess,concurrent.futures as cf
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
subprocess.run(['g++','-O3','-std=c++17','core.cpp','-o','core'],check=True)
jobs=[]
for k in (320,640):
 for D in (5,6):
  for name in ['flat','ds']:jobs.append((name,k,D,1,0,0))
  for g in (1,8):
   for j in (0,4):jobs.append(('pulse',k,D,g,j,0))
   jobs.append(('flow',k,D,g,0,0))
   for A in (.1,.25):
    for j in range(1,5):jobs.append(('flow',k,D,g,j,A))
def go(job):
 name,k,D,g,j,A=job
 file='_'.join(map(str,job))+'.csv'
 Z=1.30 if name=='flow' else 5.2
 r=subprocess.run(list(map(str,['./core',k,k,name,.30 if name=='pulse' else 0,.75 if name=='pulse' else .8,A,.95,file,Z])),env=dict(os.environ,N=str(D-2),MODE=str(j),GAM=str(g)),capture_output=True)
 return [*job,file,r.returncode,r.stderr.decode()]
with cf.ThreadPoolExecutor(5) as pool,open('index.csv','w') as stream:
 w=csv.writer(stream);w.writerow('case k D gamma mode amp file code mass13'.split())
 for row in pool.map(go,jobs):w.writerow(row);stream.flush()
Path('core').unlink()
