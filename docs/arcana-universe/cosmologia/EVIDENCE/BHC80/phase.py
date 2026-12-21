from audit import *
import subprocess,concurrent.futures as cf
s=Path('core.cpp').read_text()
s=s.replace('if(seed && mode>0){','''if(mode==5)y[i][11]=med*y[i][2];
  if(mode==6){
   y[i][5]=med*y[i][2];y[i][2]*=sqrt(1-med*med);
   y[i][11]=med*y[i][8];y[i][8]*=sqrt(1-med*med);
  }
  if(seed && mode>0 && mode<=4){''')
Path('phase.cpp').write_text(s)
subprocess.run(['g++','-std=c++17','-O3','phase.cpp','-o','phase'],check=True)
jobs=[(D,k,g,j,A,1.30) for D in (5,6) for k in (320,640) for g in (1,8) for j in (5,6) for A in (.1,.25)]
jobs+=[(5,960,g,j,A,1.30) for g in (1,8) for j,A in [(0,0),(4,.1),(4,.25),(5,.25),(6,.25)]]
jobs+=[(6,k,g,j,A,Z) for k in (320,640) for g in (1,8) for j,A in [(0,0),(4,.1),(4,.25),(6,.25)] for Z in (1.20,1.24,1.26)]
jobs+=[(5,k,g,j,A,1.24) for k in (320,640) for g in (1,8) for j,A in [(0,0),(4,.1),(4,.25),(6,.25)]]
jobs+=[(6,960,g,j,A,1.26) for g in (1,8) for j,A in [(0,0),(4,.1),(4,.25),(6,.25)]]
def go(job):
 D,k,g,j,A,Z=job
 file='p_'+'_'.join(map(str,job))+'.csv'
 r=subprocess.run(list(map(str,['./phase',k,k,'flow',.3,.8,A,.95,file,Z])),env=dict(os.environ,N=str(D-2),MODE=str(j),GAM=str(g)),capture_output=True,check=True)
 raw=read(file);d=valid(raw)
 assert len(d)>1 and np.isfinite(d.view(float)).all()
 idx=np.flatnonzero((d['outer']>.90)&(d['core']<1/np.sqrt(1.25)))
 b=t=''
 if idx.size:b,t=d['tau'][idx[0]-1:idx[0]+1]
 return [*job,float(r.stderr),b,t,d['tau'][-1],raw['energy'][-1],max(d['nullResidual']),file]
m={}
with cf.ThreadPoolExecutor(5) as pool,open('phase.csv','w') as stream:
 w=csv.writer(stream);w.writerow('D k g j A Z M13 before loss last finalE nullErr file'.split())
 for row in pool.map(go,jobs):
  D,k,g,j,A,Z,M=row[:7]
  if j in [5,6]:assert abs(m.setdefault((D,k,g,A),M)-M)<1e-10
  w.writerow(row);stream.flush()
Path('phase').unlink()
