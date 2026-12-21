import os,csv,subprocess
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
os.chdir(Path(__file__).parent.resolve())
def initial(k,w,g,v):
 r=np.arange(13*k//10+1)/k
 z=np.clip(.5+(r-1.3)/w,0,1)
 x=1-z**3*(10+z*(-15+6*z))
 mid=lambda a:(a[1:]+a[:-1])/2
 X=mid(x)**2
 p=mid(30*(z*(1-z))**2/w)
 q=k*np.diff(x)
 flux=-np.sum(mid(r)**3*p*q)/k
 if v is None:return flux
 J=v*p*q
 E=.5*((v*p)**2+q*q)+X*(1+g+X*(g*X-2*g-.5))
 W=2*np.diff(r**4)
 m=0.
 for B,D in zip(.5*W*J/mid(r),.5*W*E):
  u=.5*(B+(B*B+4*(m+D))**.5)
  m+=2*(D+B*u)
 return m,v*flux
def fit(k,g,ref):
 M,J=initial(k,.8,ref,.95)
 def speed(w):return J/initial(k,w,g,None)
 def diff(w):return initial(k,w,g,speed(w))[0]-M
 return diff,speed
if __name__=='__main__':
 from scipy.optimize import minimize_scalar
 src=Path('../BHC78/cone.cpp').read_text()
 src=src.replace('if(name=="expand")','if(name=="expand")').replace('double b=sqrt(m)/r;', 'if(i==13*k/10)cerr<<setprecision(17)<<m;double b=sqrt(m)/r;')
 Path('check.cpp').write_text(src)
 subprocess.run(['g++','-std=c++17','-O3','check.cpp','-o','check'],check=True)
 with open('matched.csv','w') as stream:
  out=csv.writer(stream)
  out.writerow('k ref gamma branch w kick M J Mgap firstRadius tLast tBefore tBelow'.split())
  for k in (320,640):
   for ref in (1,8):
    for g in (.625,.75,1,1.5,2,4,8):
     f,s=fit(k,g,ref)
     grid=np.linspace(.35,1.6,251)
     vals=list(map(f,grid))
     roots=sorted(set(round(brentq(f,l,r),12) for l,r,a,b in zip(grid,grid[1:],vals,vals[1:]) if a*b<=0))
     if not roots:
      out.writerow([k,ref,g,'unmatched','','','','',minimize_scalar(f,bounds=(.35,1.6),method='bounded').fun]+['']*4)
     for j,w in enumerate(roots):
      v=s(w);M,J=initial(k,w,g,v)
      assert abs(f(w))<1e-8 and abs(J-initial(k,.8,ref,.95)[1])<1e-10
      path=f'r{ref}_g{g}_{k}_{j}.csv'
      run=subprocess.run(['./check',str(k),str(k),'flow','1',str(w),'0',str(v),path,'1.30'],env=dict(os.environ,GAM=str(g)),capture_output=True,check=True)
      assert abs(float(run.stderr)-M)<1e-9
      d=np.genfromtxt(path,delimiter=',',names=True)
      d=d[:np.logical_and.accumulate((d['massResidual']<.01)&(d['axisError']<.01)&(d['nullResidual']<.01)&(d['energy']<100)&(d['maxS']<2.5)).sum()]
      assert len(d) and np.isfinite(d.view(float)).all()
      ii=np.flatnonzero((d['outer']>.90)&(d['core']<1/np.sqrt(1.25)))
      i=ii[0] if ii.size else -1
      out.writerow([k,ref,g,j,w,v,M,J,f(w),d['core'][0],d['tau'][-1],d['tau'][i-1] if i>0 else '',d['tau'][i] if i>=0 else ''])
      stream.flush()
 Path('check').unlink()
