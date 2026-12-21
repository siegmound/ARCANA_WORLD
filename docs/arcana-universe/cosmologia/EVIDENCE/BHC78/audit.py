import os,csv
import numpy as np
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def read(p):return np.genfromtxt(p,delimiter=',',names=True)
def valid(d):
 return d[:int(np.logical_and.accumulate((d['massResidual']<.01)&(d['axisError']<.01)&(d['nullResidual']<.01)&(d['energy']<100)&(d['maxS']<2.5)).sum())]
rows=[]
for n,k,g,code in list(csv.reader(open('exit.csv')))[1:]:
 d=valid(read(f'{n}_{g}_{k}.csv'))
 assert len(d) and np.isfinite(d.view(float)).all()
 if g=='1':
  name=dict(wide='wide0',b50='b500',flow='cone130m0',seed='s0')[n]
  ref=valid(read(f'../BHC77/{name}_{k}_{k}.csv'))
  for field in ('x','tau','core','maxX','massResidual','nullResidual'):
   assert np.allclose(d[field],ref[field],rtol=1e-8,atol=1e-8),(n,k,field)
 def loss(key):
  t=d['tau'][(d['outer']>.90)&(d[key]<1/np.sqrt(1.25))]
  return t[0] if t.size else -1
 rows.append([n,g,k,code,d['tau'][-1],max(d['maxX']),max(d['maxCore']),max(d['native']),loss('core'),loss('native'),max(d['trap']),max(d['massResidual']),max(d['nullResidual'])])
assert len(rows)==70
with open('summary.csv','w') as f:csv.writer(f).writerows([['case','gamma','k','exit','tauLast','peakX','peakCore','sampledPeakNative','firstLoss','nativeLoss','trap','massResidual','nullResidual']]+rows)
with open('coupling.csv','w') as f:
 w=csv.writer(f);w.writerow(['c','X','F','W','kinetic','mass2','type'])
 for c in [-.25,-.1,-.05,0,.05,.1,.25,.5,1]:
  P=np.poly1d([4*c,9-2.5*c,-15-4*c,6])
  roots=[t.real for t in P.r if abs(t.imag)<1e-8 and t.real>0 and 1+c*t.real>0]
  if not roots:w.writerow([c,'','','','','','no positive stationary point'])
  for X in sorted(roots):
   F=1+c*X;W=lambda x:(2*x*x-2.5*x**4+x**6)/(1+c*x*x)**(5/3)
   K=1/F+4*c*c*X/(9*F*F);x=np.sqrt(X)
   m=4*X*np.polyder(P)(X)/(3*F**(8/3)*K)
   h=1e-4;num=(W(x+h)+W(x-h)-2*W(x))/(h*h*K)
   assert abs(m-num)<1e-4*(1+abs(m)) and K>0
   w.writerow([c,X,F,W(x),K,m,'minimum' if m>0 else 'maximum'])
