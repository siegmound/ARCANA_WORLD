from pathlib import Path
import numpy as np,os,csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
os.chdir(Path(__file__).resolve().parent)
def read(n,k=240):return np.genfromtxt(f'{n}_{k}.csv',delimiter=',',names=True)
cases=sorted(f.stem.split('_')[0] for f in Path('.').glob('*_240.csv'))
assert len(cases)==18
with open('summary.csv','w') as f:
 w=csv.writer(f);w.writerow('case k stop densityStop peakX peakCore initialMass massDrift sampledTrap sampledBelowMin endCore'.split())
 for n in cases:
  for k in (60,120,240,480):
   if k==480 and n not in ['wide','s0','p40']:continue
   d=read(n,k);e=d[-1]
   assert np.isfinite(d.view(float)).all() and e['outerActivity']<1e-8
   trap=next(iter(d['t'][d['bmax']>1]),-1)
   below=next(iter(d['t'][d['core']<1/np.sqrt(1.25)]),-1)
   drift=max(abs(d['mass']/d['mass'][0]-1))
   if k>=240:assert drift<.003
   if n.startswith('s'):assert trap==0 and below>0
   elif not n.startswith("b"):assert (trap>0)==(n in ('p40','p50','p70')) and e['peakCore']<.01
   w.writerow([n,k,e['t'],int(e['rhoMax']>100),e['peakX'],e['peakCore'],d['mass'][0],drift,trap,below,e['core']])
a=np.genfromtxt('null.csv',names=True,delimiter=',')
assert len(a)==9 and np.all(np.diff(a['constraint'].reshape(3,3),axis=1)<0)
fig,ax=plt.subplots(3,1,figsize=(9,9),layout='constrained')
for b in ax:
 b.grid(alpha=.2);b.spines[['top','right']].set_visible(False);b.set_xlabel('Tempo proprio al centro / L')
for b,label,key,names,limit,ref in zip(ax,['Campo centrale','Massimo di √m / r','Raggio del nucleo / L'],['x0','bmax','core'],[['wide','p30','p70'],['p40','p50','p70'],['st','s0','sw']],[np.sqrt(2/3),1,1/np.sqrt(1.25)],['barriera','superficie marginale','minimo di riferimento']):
 for n,c in zip(names,['#066b68','#c14920','#3751a5']):
  d=read(n);b.plot(d['t'],d[key],label=n,color=c,lw=2)
 b.axhline(limit,color='#292e3a',ls='--',label=ref);b.legend(ncol=4,fontsize=9,loc='upper left',bbox_to_anchor=(0,1.04));b.set_ylabel(label);b.margins(y=.22)
ax[0].set_xlim(.8,1.2)
fig.suptitle('ARCANA   /   Collasso 5D     •     240 intervalli per L',fontsize=16)
fig.savefig('diagnostica.png',dpi=150)
