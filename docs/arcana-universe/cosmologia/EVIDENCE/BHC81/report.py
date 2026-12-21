from audit import *
import matplotlib.pyplot as plt
from collections import Counter
import json
rows=list(csv.DictReader(open('summary.csv')))
jobs=list(csv.DictReader(open('index.csv')))
counts=Counter((r['case'],r['Z'],bool(r['loss'])) for r in rows)
print(counts)
for key in ('centerErr','budgetErr'):print(key,max(float(r[key]) for r in rows if r[key]))
assert len(rows)==len(jobs)==144
assert max(float(r['centerErr']) for r in rows)<1e-6
assert max(float(r['budgetErr']) for r in rows if r['budgetErr'])<.001
assert len(list(csv.DictReader(open('curved.csv'))))==96
with open('robust.csv','w') as stream:
 w=csv.writer(stream);w.writerow('file tight primary loose area fieldOnly trap0'.split())
 for job in jobs:
  d=data(job)
  def loss(key):
   i=np.flatnonzero((d[key]<1/np.sqrt(1.25)) & (d['areaOuter']>.90 if key=='coreAreaRadius' else True))
   return d['tau'][i[0]] if i.size else ''
  w.writerow([job['file'],*[loss(x) for x in ('coreTight','core','coreLoose','coreAreaRadius','fieldRadius')],d['trap'][0]])
fig,ax=plt.subplots(1,3,figsize=(14,4.7),layout='constrained')
for j,(key,label) in enumerate([('core','Raggio fisico ordinario / L'),('coreAreaRadius','Raggio da area totale / L'),('b','Scala centrale b')]):
 for F,color in [(-2,'#01796f'),(0,'#2d4d7b'),(2,'#bb4b2a')]:
  d=data(next(r for r in jobs if r['k']=='960' and r['gamma']=='1' and r['A']=='0.1' and r['Z']=='1.24' and int(float(r['F']))==F and r['case']==('shell' if F else 'wall')))
  ax[j].plot(d['tau'],d[key],lw=2,color=color,label=f'F₀ = {F:+d}')
 if j!=2:ax[j].axhline(1/np.sqrt(1.25),ls='--',color='#555555',lw=1)
 ax[j].set(title=label,xlabel='Tempo proprio centrale',xlim=(0,.17))
 ax[j].spines[['top','right']].set_visible(False);ax[j].grid(alpha=.14)
ax[2].legend(frameon=False)
fig.suptitle('Moto della quinta dimensione sulla parete   ·   γ = 1   ·   griglia 960',fontsize=15)
fig.savefig('confronto.png',dpi=165)
