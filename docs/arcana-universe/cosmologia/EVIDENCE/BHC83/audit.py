from interior import *
from scipy.integrate import quad
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
import csv
from collections import Counter
def read(i):return np.genfromtxt(f'case{int(i):03d}.csv',delimiter=',',names=True)
def load():
 return [r for f in ('runs','stress','refine') for r in csv.DictReader(open(f+'.csv'))]
def exact(k,rh,r):
 h,L,period,A,x,y=base(k,129)
 mu=rh*(1-h*rh**2)
 Apr=np.fft.ifft(np.fft.fft(A)*2j*np.pi*np.fft.fftfreq(len(A),period/len(A))).real[0]
 V=bg.fields(x[0],y[0],8)[0]-2
 # A'' + A'^2 = -k Q'^2/3 - h + A'^2 = -3(A'^2-h)-2 k V/3
 back=24*(h-Apr**2)**2+16*(-3*(Apr**2-h)-2*k*V/3)**2
 return back+12*mu**2/r**6
def audit():
 rows=load()
 assert len(rows)==215
 checks=[]
 with open('validity.csv','w') as stream,open('crossings.csv','w') as cross:
  w=csv.writer(stream);c=csv.writer(cross)
  w.writerow('id status validSamples tau rmin relK exactErr exactTauErr'.split())
  c.writerow('id n field tau0 tauLower tauUpper parityError'.split())
  for r in rows:
   i=int(r['id'])
   if r['status']=='no_real_data':
    w.writerow([i,'no_real_data']+['']*6);continue
   d=read(i);assert all(np.all(np.isfinite(d[key])) for key in d.dtype.names)
   m=(d['ham']<.01)&(d['mom']<.01)
   a=d[:np.logical_and.accumulate(m).sum()]
   assert len(a)>1
   status='valid' if len(a)==len(d) and r['status']=='reached' else 'cut'
   err=et=''
   k,rh=float(r['k']),float(r['rh'])
   if i<138 and all(float(r[key])==val for key,val in zip(('b','p','amp'),(1,0,0))):
    err=max(abs(a['K0']/exact(k,rh,rh*a['rmin'])-1))
    h=base(k,129)[0];mu=rh*(1-h*rh**2)
    tau=quad(lambda R:1/np.sqrt(mu/R-1+h*R**2),rh*a['rmin'][-1],rh*.8,epsabs=1e-12)[0]
    et=abs(tau-a['tau'][-1])
    assert err<1e-5 and et<1e-5
   w.writerow([i,status,len(a),a['tau'][-1],a['rmin'][-1],a['maxAbsK'][-1]/a['maxAbsK'][0],err,et])
   if i>=320 and i<=325:
    for key,other in [('x0','y0'),('y1','x1')]:
     f=CubicSpline(a['t'],a[key]);q=CubicSpline(a['t'],a['tau'])
     for j in np.flatnonzero(a[key][1:]*a[key][:-1]<0):
      t=brentq(f,a['t'][j],a['t'][j+1])
      c.writerow([i,r['n'],key,q(t),a['tau'][j],a['tau'][j+1],max(abs(a[other]))])
   checks.append((i,status))
 print(Counter(z for i,z in checks),[i for i,z in checks if z=='cut'])
 d=list(csv.DictReader(open('validity.csv')))
 print('exact',max(float(r['exactErr']) for r in d if r['exactErr']),max(float(r['exactTauErr']) for r in d if r['exactTauErr']))
 for key in ['circle','Kmax','area','tau']:
  for n1,n2 in [(65,129),(129,257),(513,1025)]:
   def sel(n):return {tuple(r[x] for x in ('k','rh','p','b','amp','target','shift','speed')):float(r[key]) for r in rows if int(r['n'])==n and (int(r['id'])<138 or int(r['id']) in [317,318,319,326,327,328])}
   m,p=sel(n1),sel(n2)
   print(key,n1,n2,len(m.keys()&p.keys()),max(abs(m[x]/p[x]-1) for x in m.keys()&p.keys()))
if __name__=='__main__':audit()
