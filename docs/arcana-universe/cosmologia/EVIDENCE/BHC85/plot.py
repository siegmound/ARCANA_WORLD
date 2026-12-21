import numpy as np
from scipy.interpolate import CubicSpline
import matplotlib.pyplot as plt
def read(n):return np.genfromtxt(n+'.csv',names=True,delimiter=',')
a=read('g256_0.55_8_1')[:21];b=read('g320_0.35_8_1')[:20]
z=read('exchange')[:71];t=a['tau']
fig,axes=plt.subplots(1,3,figsize=(14,4.7),layout='constrained')
blue,teal,red='#223d62','#037969','#b23c28'
for ax in axes:
 ax.spines[['top','right']].set_visible(False);ax.grid(alpha=.16);ax.set_xlabel('Tempo proprio centrale τ');ax.axvline(.45979,color=red,ls='--',lw=1.5)
axes[0].plot(z['tau'],z['x'],color=blue,lw=2,label='Campo x al centro')
axes[0].step(z['tau'],z['winding'],where='post',color=teal,lw=2,label='Giri sul primo anello')
axes[0].set_title('Il campo attraversa lo zero')
axes[0].axhline(0,color='grey',lw=.8)
axes[0].legend(frameon=False,loc='lower left')
axes[1].plot(z['tau'],z['integral'],color=teal,lw=2.5)
axes[1].set_title('Scambio locale cumulato')
axes[1].set_ylabel('Contributo del termine di interazione')
axes[2].plot(t[:20],a['Kaxis'][:20],color=blue,lw=2.6,label='256 · griglia concentrata')
axes[2].plot(b['tau'],b['Kaxis'],'o',ms=5,mfc='none',mec=teal,label='320 · controllo')
axes[2].plot(t[19:],a['Kaxis'][19:],':',color=red)
axes[2].set_yscale('log');axes[2].set_title('Kretschmann centrale in 5D');axes[2].legend(frameon=False)
fig.suptitle('ARCANA v0.3.85     |     Transizione a τ ≈ 0,460     |     Candidato B, c = 8',fontsize=15)
fig.savefig('winding.png',dpi=180)
assert max(abs(a['Kaxis'][:20]/b['Kaxis']-1))<.002
assert np.all(np.diff(a['Kaxis'])>0)
checks=np.loadtxt('sync.csv',delimiter=',',skiprows=1)
pred=CubicSpline(t[:20],a['x'][:20])(checks[:,0])
print('max dx',max(abs(pred-checks[:,1])))
assert max(abs(pred-checks[:,1]))<.0001
