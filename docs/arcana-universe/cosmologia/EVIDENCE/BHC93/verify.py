from pathlib import Path
import numpy as np,pandas as pd,matplotlib.pyplot as plt
import os
os.chdir(Path(__file__).parent)
a=pd.read_csv('curved.csv')
assert len(a.groupby(['N','K','P']))==30
assert a.flux.max()<=-.05+1e-10 and a.maxRate.max()<0 and a.theta.max()<0
assert a[a.P==0].roots.max()==0
q=a[(a.N==768)&(a.P==1.5)]
assert len(q[q.timelike==2].groupby('K'))==5
assert q[['resPlus','resMinus']].max().max()<4e-9
assert q[['ham','mom']].max().max()<1.3e-7
data=[]
for name in ['n320_0_8','n256_0_8','n256_1_8']:
 b=pd.read_csv(name+'_radial.csv');d=b[b.t>0]
 assert len(b)==319 and len(d)==308 and b.norm2.min()>.91
 assert b.wallOut.min()>.96 and b.wallIn.max()<-1.14 and d.theta.max()<0
 assert d.maxTest.max()<-.054 and d.bestAnti.max()<-.055 and b.nAnti.max()==0
 assert sum(d.maxIn>0)==12 and sum(d.bestTrap<0)==294 and d.worstTrap.min()>1.3
 assert b[['H','M','GH']].max().max()<.00026
 data.append(b)
for other in data[1:]:
 assert (other.wallOut-data[0].wallOut).abs().max()<6e-8
b=data[0]
fig,ax=plt.subplots(1,3,figsize=(14,4.7),layout='constrained')
fig.suptitle('ARCANA    /    v0.3.93     •     Curvatura e segnali di espansione',weight='bold',color='#17354c',fontsize=16)
c,g,r='#194c74','#067469','#ad4028'
rates=q.groupby('K').theta.max()
ax[0].bar(np.arange(5),rates,color=[g,g,c,r,r],width=.7)
ax[0].set_xticks(range(5),['−0,01','−0,0025','0','0,0025','0,01'])
for i,z in enumerate(rates):ax[0].text(i,z-.012,f'{z:.3f}'.replace('-','−').replace('.',','),ha='center',va='top',fontsize=9)
ax[0].set(ylim=(-.49,.035),title='Pareti su sezioni a curvatura costante',ylabel='Massimo tasso di espansione 3D',xlabel='Curvatura iniziale K')
for field,col,label in [('wallOut',g,'Uscente'),('wallIn',r,'Entrante')]:
 w=b.groupby('t')[field]
 ax[1].fill_between(w.min().index,w.min(),w.max(),color=col,alpha=.25)
 ax[1].plot(w.mean(),color=col,label=label)
ax[1].set(title='Sfere sulla parete radiale',xlabel='Tempo armonico',ylabel='Espansioni nulle   •   media e intervallo')
ax[1].legend(frameon=False,loc='center right')
p=b.groupby('t').max()
ax[2].plot(p.index,p.maxTest,color=c,lw=2.3,label='Limite al raggio massimo')
ax[2].plot(p.index,p.bestAnti,color=r,ls='--',label='Miglior valore congiunto')
ax[2].set(title='Superfici chiuse 5D',xlabel='Tempo armonico',ylabel='Test di segno   •   richiesto valore positivo')
ax[2].legend(frameon=False,loc='lower left',fontsize=9)
for a1 in ax:
 a1.axhline(0,color='#273d53',lw=.9);a1.spines[['top','right']].set_visible(False);a1.grid(axis='y',alpha=.15)
fig.savefig('curvatura.png',dpi=180)
print('OK')
