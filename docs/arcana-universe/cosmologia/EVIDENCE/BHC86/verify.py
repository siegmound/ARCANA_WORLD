from core import *
import matplotlib.pyplot as plt
def read(n):return np.genfromtxt(n+'.csv',names=True,delimiter=',')
a=read('g256_0.55_8_1')[:20];b=read('g320_0.35_8_1')
assert len(a)==len(b)==20
# homogeneous massless scalar flat 4-space FLRW exact test of Jacobi integration
t=np.linspace(0,.6,121)
tidal=CubicSpline(t,3/16/(1-t)**2)
sol=solve_ivp(lambda s,y:[y[1],-tidal(s)*y[0]],(0,.6),[1,-.25],rtol=1e-11,atol=1e-13,t_eval=t)
assert np.max(abs(sol.y[0]-(1-t)**.25))<1e-7
def rays(name,sub,sign):
 d=read(f'rays_{name}_{sub}')
 return d[(d['sign']==sign)&(d['t']<.96)]
for data in [a,b]:
 assert max(abs((3*data['Er']+data['Eu'])/data['Rnn']-1))<.0002
 assert np.all(np.diff(data['volume'])<0)
 assert max(abs(data['error']))/data['energy'][0]<.0001
for key in ('volume','Kaxis','theta','energy'):
 assert max(abs(a[key][1:]/b[key][1:]-1))<.001
for sign in [1,-1]:
 ref=rays('g320_0.35_8_1',10,sign)
 for name in ['g320_0.35_8_1','g256_0.55_8_1']:
  for sub in (5,10):
   v=rays(name,sub,sign)
   assert max(v['thetaMax'])<0 and min(v['minRatio'])>0
   assert max(abs(v['areaRatio']-ref['areaRatio']))<1e-4
d=read('adaptive')
d=d[np.logical_and.accumulate((d['GH']<.01)&(d['H']<.01)&(d['M']<.01))]
print('restart end and max rel K',d['t'][-1],max(abs(d['Kaxis']/a['Kaxis'][:len(d)]-1)))
fig,ax=plt.subplots(1,3,figsize=(14,4.6),layout='constrained')
navy='#183654';teal='#087969';red='#b6472b'
for p in ax:
 p.grid(alpha=.18);p.spines[['top','right']].set_visible(False)
 p.set_xlabel('Tempo proprio al centro τ')
ax[0].plot(a['tau'],a['volume'],color=navy,lw=2.6,label='Volume in 4 dimensioni')
ax[0].plot(a['tau'],a['A']**3,color=teal,lw=2.6,label='Volume ordinario in 3D')
ax[0].set_title('Volume relativo in caduta libera')
for s,col,label in [(1,teal,'Verso l’esterno'),(-1,navy,'Verso l’interno')]:
 v=rays('g320_0.35_8_1',10,s)
 ax[1].plot(b['tau'][3:],v['areaRatio'],color=col,lw=2.6,label=label)
ax[1].set_title('Area relativa dei fronti luminosi')
for p in ax[:2]:
 p.legend(frameon=False,loc='lower left');p.set_ylim(0,1.05)
ax[2].plot(a['tau'],a['Kaxis'],color=red,lw=2.5,label='Griglia 256')
ax[2].plot(b['tau'],b['Kaxis'],'o',mfc='none',mec=navy,label='Griglia 320')
ax[2].set_yscale('log');ax[2].set_title('Curvatura centrale di Kretschmann')
ax[2].legend(frameon=False)
fig.suptitle('ARCANA v0.3.86    |    Collasso del candidato B    |    c = 8',fontsize=15)
fig.savefig('extension.png',dpi=180)
# Purely kinematic positive test, not a model change
s=np.linspace(-.6,.6,121)
ctrl=solve_ivp(lambda t,y:[y[1],y[0]],(-.6,.6),[np.cosh(.6),-np.sinh(.6)],t_eval=s,rtol=1e-11,atol=1e-13)
assert max(abs(ctrl.y[0]-np.cosh(s)))<1e-8 and ctrl.y[1,0]<0<ctrl.y[1,-1]
