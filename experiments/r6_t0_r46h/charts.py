from inventory import W,read
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','svg.hashsalt':'hch'})
r=read(W/'horizon_budget.json');c=['#00766F','#2454A6','#B4472E'];labels=['100 ka','1 Ma','21 Ma','210 Ma']
fig,ax=plt.subplots(figsize=(10.5,5.6),layout='constrained')
for j,label in enumerate(['Lean','Centrale','Denso']):
 y=[v['total']/1e9 for v in r[j::3]]
 ax.plot(labels,y,marker='o',ms=7,lw=2.4,color=c[j],label=label)
ax.axhline(500,ls='--',color='#283440',label='Budget 500 GB')
ax.set_yscale('log');ax.grid(axis='y',alpha=.2);ax.set_ylabel('GB decimali · scala logaritmica')
ax.set_title('ARCANA R46-H   /   Custodia e domini futuri',loc='left',pad=19,fontweight='bold',size=16)
ax.legend(frameon=False,ncols=2);ax.set_xlabel('Scenari di capacità condizionati alle ipotesi di replay e campionamento')
fig.savefig(W/'horizons.svg',metadata={'Date':None});plt.close(fig)
fig,ax=plt.subplots(figsize=(11,6),layout='constrained')
v=r[-3];keys=['custody','reserve','scratch','history','log','domains','cache','replication'];b=np.array([v[k] for k in keys])/1e9
y=np.r_[0,np.cumsum(b)[:-1]];ax.bar(range(len(b)),b,bottom=y,color=c[0]);ax.bar(8,b.sum(),color=c[1])
for i,val in enumerate([*b,b.sum()]):ax.text(i,(y[i] if i<8 else 0)+val+b.sum()*.02,f'{val:,.2f}',ha='center',fontsize=10)
ax.axhline(500,ls='--',color=c[2],label='500 GB');ax.set_ylim(0,b.sum()*1.14);ax.set_ylabel('GB decimali')
ax.set_xticks(range(9),['Custodia','Riserva','Scratch','Ancore','Log','Domini','Cache','Repliche','Totale'],rotation=20)
ax.set_title('210 Ma   /   Scenario lean, una copia dei nuovi dati',loc='left',pad=18,size=16,fontweight='bold')
ax.legend(frameon=False);fig.savefig(W/'waterfall.svg',metadata={'Date':None})
