from pathlib import Path
import numpy as np,pandas as pd,os,json
import matplotlib.pyplot as plt
os.chdir(Path(__file__).parent)
def read(n):return pd.read_csv(n+'.csv')
runs=['n320_0_8','n256_0_8','n256_1_8']
a=read(runs[0]+'_mots');b=read('birth320');f=read('fold')
for name in runs:
 v=read(name+'_velocity');assert len(v)==21 and v.iloc[:,1:].min().min()>1
 d=read(name+'_mots');e=read(name+'_energy')
 assert len(d)==50 and d.residual.max()<4e-6 and d.inMax.max()<-.62
 assert d.innerMax.max()<0 and d.outerMin.min()>0 and max(abs(a.hi-d.hi))<5e-7
 assert e.sec.min()<-8 and e.violations.max()<.001
 assert (np.diff(d[d.modes==12].area)>0).all()
for n in (256,320):
 z=read('birth'+str(n))
 assert max(abs(z.meanR-b.meanR).dropna())<1e-5
 assert z[z.branch!=0].t.min()==.015 and z.inMax.max()<0
assert f.t.between(.01334,.01336).all() and f.out15.max()<0 and f.in15.max()<0 and f.sysErr.max()<2e-6
assert read('initial_energy').energy.min()<-.7
a=a[a.modes==12]
d=read('closed');assert len(d)==72 and d.error.max()<1e-10
assert np.allclose(d.iloc[:36,6:],d.iloc[36:,6:],atol=1e-9,rtol=0,equal_nan=True) and sum(d.roots==2)==42
for b0 in (9,9.5):
 for X in np.roots([24,-33,b0]):assert X*(b0-16.5*X+8*X**2)-2<0
fig,ax=plt.subplots(1,3,figsize=(14.5,4.9),layout='constrained')
fig.suptitle('ARCANA    /    Superfici marginali nel collasso 5D',weight='bold',color='#17354c',fontsize=16)
c,g,o='#194c74','#067469','#a84924'
for j in (0,1):
 for sign,color,label in [(1,c,'Esterna'),(-1,o,'Interna')]:
  s=b[b.branch==sign]
  if j==0:s=s[s.t<=.05]
  ax[j].plot(s.t,s.meanR,color=color,lw=2.2,label=label)
 ax[j].scatter(f.t.iloc[-1],f.radius.iloc[-1],color='#39273d',s=30,zorder=3)
 ax[j].set(ylabel='Raggio coordinato medio',xlabel='Tempo armonico')
ax[0].axvspan(.0125,.015,color=g,alpha=.12)
ax[0].set(title='Prime due soluzioni',xlim=(0,.05))
ax[0].legend(frameon=False)
ax[1].plot(a.t,a.c0,color=c,lw=2.2)
ax[1].set(title='Evoluzione dei due rami')
ax[2].plot(a.t,a.area,color=g,lw=2.2,marker='o',ms=3)
ax[2].set(title='Superficie marginale esterna',xlabel='Tempo armonico',ylabel='Area tridimensionale propria')
for u in ax:u.grid(alpha=.14);u.spines[['top','right']].set_visible(False)
fig.supxlabel('Il punto indica la stima di comparsa. Il ramo interno è seguito fino a t = 0,40. Le unità sono quelle del modello.',fontsize=10)
fig.savefig('marginali.png',dpi=180)
print('OK')
