from pathlib import Path
import numpy as np,csv,os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
os.chdir(Path(__file__).resolve().parent)
def read(n,k='320_320'):
 d=np.genfromtxt(n+'_'+k+'.csv',names=True,delimiter=',')
 assert np.isfinite(d.view(float)).all()
 ok=(d['nullResidual']<.01)&(d['massResidual']<.01)&(d['axisError']<.01)&(d['energy']<100)&(d['maxS']<2.5)
 return d[:int(np.sum(np.logical_and.accumulate(ok)))]
files=sorted(Path('.').glob('*_*_*.csv'))
assert len(files)==210
with open('summary.csv','w') as f:
 w=csv.writer(f);w.writerow('case grid endGrid tauValid maxX maxCore lastCore sampledBelow trap anti maxNull maxAxis maxMass maxMed2'.split())
 for p in files:
  n,k=p.stem.split('_',1);d=read(n,k)
  assert len(d)>0
  b=d["tau"][(d["core"]<1/np.sqrt(1.25))&(d["outer"]>.90)]
  w.writerow([n,k,int(d[-1]['k']),d[-1]['tau'],max(d['maxX']),max(d['maxCore']),d['core'][-1],b[0] if len(b) else -1,*[max(d[x]) for x in ('trap','anti','nullResidual','axisError','massResidual','maxMed2')]])
  if n=='ds':
   assert max(abs(d['tau']-np.log1p(d['t'])))<1e-6 and max(abs(d['rProbe']-1/(1+d['t'])))<1e-6
  if n=='flat':assert max(abs(d['massResidual']))<1e-7
  if not n.startswith('e') or n.startswith('equal'):assert max(d['anti'])==0
fig,axes=plt.subplots(2,1,figsize=(9,7),layout='constrained')
for ax,groups,field,ref,title in zip(axes,[[('wide0','Solo x'),('wide1','Mediatori aggiunti'),('equalwide0','A massa invariata')],[('s0','Seme'),('flow10','Spinta 0,70'),("cone130m0","Spinta 0,95"),("cone130m1","0,95 con mediatori"),('push00','Impulso 0,75')]],['x','core'],[np.sqrt(2/3),1/np.sqrt(1.25)],['Campo centrale x','Raggio diagnostico / L']):
 for (n,label),color in zip(groups,['#126864','#b5451c','#3954a3',"#873665","#807000"]):
  d=read(n,"640_640" if n.startswith("cone") else "320_320");ax.plot(d['tau'],d[field],label=label,c=color,lw=2);ax.scatter(d['tau'][-1],d[field][-1],s=22,color=color)
 ax.axhline(ref,c='#333',ls='--',label='Soglia')
 ax.set_ylabel(title);ax.grid(alpha=.21);ax.set_xlabel('Tempo proprio al centro / L');ax.legend(ncol=2,fontsize=9,loc='lower left');ax.spines[['right','top']].set_visible(False)
axes[0].set_xlim(.98,1.16);axes[0].set_ylim(-.35,1.16)
axes[1].set_ylim(.1,1.08)
fig.suptitle('ARCANA  /  Collasso 5D     •     Il punto indica l’ultimo campione accettato',fontsize=14)
fig.savefig('diagnostica.png',dpi=150)
