from evolve import *
import pandas as pd
import matplotlib.pyplot as plt
d=pd.read_csv('results.csv')
b=d[(d['mode']=='bias')&(d.P==1.5)&(d.H0==-.05)]
assert len(d.groupby(['mode','N','P','H0']))==93
for n,tol in [(192,3e-5),(384,2e-6),(768,1.3e-7)]:
 a=b[b.N==n]
 assert max(a.ham.max(),a.mom.max())<tol
 assert a.winding.abs().max()<1e-10 and a.minR.min()>.91 and a.nullmax.max()<0
 assert a[a.zeros>0].t.min()==1.3 and a[a.timelike==2].t.min()==1.6
 q=a[(a.plus<.25)&(a.minus<.25)&(a.peakdist<.25)&(a.timelike==2)&(a.zeros==2)]
 assert len(q)==17 and q.high.max()<0 and abs(q.sep.iloc[-1]-9.1284)<.002
 assert min(q.aFrac.min(),q.phiFrac.min())>.98
f=np.load('bias_1.5_768_-0.05.npz')
t=f['t'];s=f['s'];z=np.arange(768)*L/768
fig,ax=plt.subplots(1,3,figsize=(14,4.6),layout='constrained')
fig.suptitle('ARCANA   /   v0.3.92      •      Due pareti in una geometria in contrazione',fontsize=15,weight='bold',color='#17354c')
c,r,g='#174976','#b24534','#047963'
x=s[:,0,2]
u=ax[0].pcolormesh(z,t,x,vmin=-1.05,vmax=1.05,cmap='RdBu',shading='auto')
ax[0].contour(z,t,x,[0],colors='black',linewidths=1)
ax[0].set(xlabel='Coordinata periodica z',ylabel='Tempo conforme',title='Campo x   •   nero = cambio di segno')
fig.colorbar(u,ax=ax[0],shrink=.75)
ax[1].plot(t,a.length,label='Circonferenza',color=c,lw=2.2)
ax[1].plot(t,a.sep,label='Arco minore tra gli zeri',color=g,lw=2.2)
ax[1].set(title='Distanze nella quinta dimensione',ylabel='Lunghezza propria',ylim=(0,20))
ax[2].plot(t,a.high,color=r,label='Espansione sulla parete',lw=2.2)
ax[2].axhline(0,color='black',lw=1)
ax[2].set(title='Volume tridimensionale in calo',ylabel='Tasso di espansione locale',ylim=(-1.25,.1))
for p in ax[1:]:
 p.axvspan(3.5,4.3,color=g,alpha=.09,label='Due fasi riconoscibili')
 p.set_xlabel('Tempo conforme');p.grid(alpha=.16);p.legend(fontsize=8,loc='lower left' if p==ax[2] else 'upper left')
 p.spines[['top','right']].set_visible(False)
fig.savefig('coppia.png',dpi=165)
print('OK')
