import os,csv
import numpy as np
from pathlib import Path
from scipy.integrate import solve_ivp
os.chdir(Path(__file__).resolve().parent)
def read(fn):return np.genfromtxt(fn,names=True,delimiter=',')
def valid(d):
 return d[:np.logical_and.accumulate((d['massResidual']<.01)&(d['axisError']<.01)&(d['nullResidual']<.01)&(d['energy']<100)&(d['maxS']<2.5)).sum()]
def rhs(t,u,n,g):
 x,p,a,y=u[:4];v=u[4:];X=x*x+y*y
 U=X*(1+g+X*(g*X-2*g-.5))+.5*y*y+(1+.25*X)*p*p+(1.5+.25*X)*a*a
 F=2*(1+g)-(8*g+2)*X+6*g*X*X+.5*(p*p+a*a)
 grad=np.array([F*x,(2+.5*X)*p,(3+.5*X)*a,(1+F)*y])
 return np.r_[v,(n+1)*np.sqrt(v@v+2*U)*v-grad]
def center(n,g,j,A):
 u=np.zeros(8);u[0]=1
 if j==4:u[5:]=A/np.sqrt(3)
 elif j:u[{1:7,2:5,3:6}[j]]=A
 def event(t,u,*args):return u[4:]@u[4:]-.1
 event.terminal=True
 return solve_ivp(rhs,[0,.25],u,args=(n,g),events=event,dense_output=True,rtol=1e-11,atol=1e-13)
if __name__=='__main__':
 cases=list(csv.DictReader(open('index.csv')))
 assert len(cases)==96
 masses={};rows=[]
 for row in cases:
  name=row['case'];k,D,g,j=map(int,[row[x] for x in ('k','D','gamma','mode')]);A=float(row['amp'])
  assert row['code']=='0'
  raw=read(row['file']);d=valid(raw)
  assert len(d)>1 and np.isfinite(d.view(float)).all()
  key=name,k,D,g,A
  m=float(row['mass13']);assert abs(masses.setdefault(key,m)-m)<1e-10
  before=loss=ode=ce=overlap=''
  if name in ['flat','ds']:
   assert max(abs(d['tau']-(np.log1p(d['t']) if name=='ds' else d['t'])))<1e-7
   assert max(abs(d['Ricci']-(D*(D-1) if name=='ds' else 0)))<1e-4
  if name=='flow':
   idx=np.flatnonzero((d['outer']>.90)&(d['core']<1/np.sqrt(1.25)))
   if idx.size:before,loss=d['tau'][idx[0]-1:idx[0]+1]
   sol=center(D-2,g,j,A)
   if sol.t_events[0].size:ode=sol.t_events[0][0]
   a=d[d['tau']<=sol.t[-1]]
   ce=np.max(abs(sol.sol(a['tau'])[:5]-np.array([a[x] for x in ['x','phi','a','yCenter','P']])))
   if j==0 and D==5:
    ref=valid(read('../BHC78/flow_%s_%s.csv'%(g,k)))
    u,i,b=np.intersect1d(d['t'],ref['t'],return_indices=True)
    overlap=len(u)
    assert len(u)>25
    for f in ('tau','core','x','rProbe'):assert np.allclose(d[f][i],ref[f][b],atol=1e-7,rtol=1e-7)
  rows.append([name,k,D,g,j,A,before,loss,d['tau'][-1],ode,ce,overlap,max(d['maxX']),max(d['maxCore']),max(d['yMax']),max(d['trap']),max(d['anti']),max(d['nullResidual']),max(d['massResidual']),raw['energy'][-1]])
 with open('summary.csv','w') as stream:
  w=csv.writer(stream);w.writerow('case k D g j A previous loss last centerKloss centerError common peakX peakCore peakY trapped anti nullErr massErr terminalEnergy'.split());w.writerows(rows)
