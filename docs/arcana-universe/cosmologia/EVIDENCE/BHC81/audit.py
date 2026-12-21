from hom import *
from scipy.integrate import cumulative_trapezoid as cum
def data(row):
 d=np.genfromtxt(row['file'],delimiter=',',names=True)
 mask=(d['axis']<.01)&(d['massErr']<.01)&(d['nullErr']<.01)&(d['maxS']<2.5)&(d['energy']<100)&(d['outer']>.90)
 return d[:np.logical_and.accumulate(mask).sum()]
if __name__=='__main__':
 rows=list(csv.DictReader(open('index.csv')));assert len(rows)==144
 cache={};mass={}
 with open('summary.csv','w') as stream:
  w=csv.writer(stream);w.writerow('k gamma F A Z case previous loss fieldLoss end bEnd thetaEnd peakK centerErr budgetErr gradientRatio workInt maxMassErr maxNullErr'.split())
  for row in rows:
   k,g,F,A,Z=map(float,list(row.values())[:5]);name=row['case']
   d=data(row);assert len(d)>1 and np.isfinite(d.view(float)).all()
   t=d['tau'];Fin=0 if name=='shell' else F;key=g,Fin,A
   if name=='flat':
    assert max(abs(d['ricci5']))<1e-6 and max(abs(t-d['t']))<1e-7
    ce=0
   else:
    if key not in cache:cache[key]=solve(-np.sqrt(2*(1+A*A)+Fin*Fin/4)-Fin/2,Fin,A,g,.35,1e-12)[-1]
    sol=cache[key];assert t[-1]<sol.t[-1]
    u=sol.sol(t)
    ce=max(max(abs(np.exp(u[1])-d['b'])),max(abs(3*u[2]+u[3]-d['theta'])),max(abs(u[4]-d['x'])),max(abs(.5*np.sum(u[8:]**2,axis=0)-d['Kcenter'])))
    if name=='ds':
     assert max(abs(d['ricci5']-20))<1e-5 and max(abs(d['b']-np.exp(-t)))<1e-6
    if name in ('wall','shell'):
     assert abs(mass.setdefault((k,g,abs(F),A,Z,name),d['edgeMass'][0])-d['edgeMass'][0])<1e-10
   use=d[d['source']>0]
   be=ratio=wi=''
   if len(use)>1:
    integ=lambda x:cum(use[x],use['t'],initial=0)
    S=integ('source');G=integ('gradient');wi=integ('work')[-1]
    be=max(abs(use['integral']-use['integral'][0]-S-G))/(abs(S[-1])+abs(G[-1]))
    ratio=G[-1]/S[-1]
   def loss(key):
    i=np.flatnonzero(d[key]<1/np.sqrt(1.25))
    return (t[max(i[0]-1,0)],t[i[0]]) if i.size else ('','')
   w.writerow(list(row.values())[:6]+[*loss('core'),loss('fieldRadius')[1],t[-1],d['b'][-1],d['theta'][-1],max(d['Kcenter']),ce,be,ratio,wi,max(d['massErr']),max(d['nullErr'])])
