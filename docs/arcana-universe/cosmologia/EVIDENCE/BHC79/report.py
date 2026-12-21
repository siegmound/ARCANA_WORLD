from match import *
from collections import Counter
import matplotlib.pyplot as plt
rows=list(csv.DictReader(open('matched.csv')))
counts=Counter('no' if r['branch']=='unmatched' else 'cut' if not r['tBelow'] else 'init' if float(r['tBelow'])==0 else 'loss' for r in rows)
assert counts==dict(loss=26,init=12,no=8,cut=2)
assert len(list(csv.DictReader(open('static.csv'))))==24
assert len(list(csv.DictReader(open('extended.csv'))))==8
fig,ax=plt.subplots(figsize=(8,4.4),layout='constrained')
for j,col,label in [(0,'#006c73','0,69078'),(1,'#993e17','0,80000')]:
 for k in (320,640):
  d=np.genfromtxt(f'r8_g8_{k}_{j}.csv',delimiter=',',names=True)
  d=d[:np.logical_and.accumulate((d['massResidual']<.01)&(d['axisError']<.01)&(d['nullResidual']<.01)&(d['energy']<100)&(d['maxS']<2.5)&(d['outer']>.90)).sum()]
  ax.plot(d['tau'],d['core'],color=col,ls='-' if k==640 else ':',label=f'w ≈ {label}   ·   {k}')
  i=np.flatnonzero(d['core']<1/np.sqrt(1.25))[0]
  if k==640:ax.scatter(d['tau'][i],d['core'][i],color=col)
ax.axhline(1/np.sqrt(1.25),ls='--',color='#566273',label='Soglia')
ax.set(title='Stessa massa e stesso flusso integrato iniziali, γ = 8',xlabel='Tempo proprio centrale',ylabel='Raggio connesso / L')
ax.grid(alpha=.14);ax.legend(frameon=False,fontsize=9);ax.spines[['top','right']].set_visible(False)
fig.savefig('confronto.png',dpi=180)
