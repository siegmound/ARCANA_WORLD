from measure import *
from scipy.optimize import brentq
def read(name):return np.genfromtxt(name+'.csv',names=True,delimiter=',')
def good(a):return a[np.logical_and.accumulate((a['H']<.01)&(a['M']<.01)&(a['GH']<.01))]
def crossings(w):
 x,y=w[...,0],w[...,1];a,b=np.roll(x,-1,axis=-1),np.roll(y,-1,axis=-1)
 return (((y<=0)&(b>0)&(x*b-a*y>0)).astype(int)-((b<=0)&(y>0)&(x*b-a*y<0))).sum(axis=-1)
def tube(name):
 n,e,c,fi=map(float,name[1:].split('_'));n=int(n)
 h,r,u,J,B=grid(n,e)
 a=good(read(name))
 for i,z in enumerate(a['zero']):
  if not np.isfinite(z):continue
  v=np.load(f'{name}_{i:02}.npy')
  sp=CubicSpline(r[:len(v),0],v[:,0,:]);row=sp(z)
  slope=-row[18]/sp(z,1)[7]
  norm=row[0]+2*slope*row[1]+row[3]*slope**2
  dy=CubicSpline(r[:len(v),0],(v[:,1,8]-v[:,-1,8])/(2*u[0,1]))(z)
  yield [name,i*.05,z,slope,norm,sp(z,1)[7]*dy,abs(row[8])]
with open('tube.csv','w') as f,open('validity.csv','w') as b:
 wr=csv.writer(f);wr.writerow('name t r speed norm jacobian yabs'.split())
 wb=csv.writer(b);wb.writerow('name samples valid lastTau tauZero KaxisLast'.split())
 for p in sorted(Path('.').glob('g*.csv')):
  name=p.stem;d=read(name);v=good(d);tau=v['tau']
  root=brentq(CubicSpline(tau,v['x']),0,tau[-1]) if min(v['x'])<0 else ''
  wb.writerow([name,len(d),len(v),tau[-1],root,v['Kaxis'][-1]])
  wr.writerows(tube(name))
z=np.load('central.npz')
# Include the time-symmetric metric slice
a=initial(192,.35,8)
v=np.concatenate([a[None,:3,0],z['v']])
v=(9*v[:,0]-v[:,1])/8
alpha=np.sqrt(-v[:,0]);tau=cumulative_simpson(alpha,dx=.01,initial=0)
x=v[:,7];phi=v[:,9];power=-.5*phi**2*x*v[:,18]/alpha
energy=cumulative_simpson(power,x=tau,initial=0)
loops=np.concatenate([a[None,0,:,7:9],z['loops']])
w=loops[:,:,0]+1j*loops[:,:,1]
count=crossings(loops)
assert np.all(count==np.rint(np.angle(np.roll(w,-1,axis=1)/w).sum(axis=1)/(2*np.pi)))
np.savetxt('exchange.csv',np.c_[np.arange(len(x))*.01,tau,x,phi,power,energy,count],delimiter=',',header='t,tau,x,phi,source,integral,winding',comments='')
i=np.flatnonzero(np.diff(count))[0]
print(i,tau[i:i+2],brentq(CubicSpline(tau,x),tau[i],tau[i+1]),energy[i:i+2],energy[70])
