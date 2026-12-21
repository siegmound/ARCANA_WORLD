from audit import *
import matplotlib.pyplot as plt
fig,axs=plt.subplots(1,3,figsize=(14,4.7),layout='constrained')
for i,col,tag in [(126,'#284875','Equilibrio'),(129,'#027869','Compressione'),(131,'#b84925','Espansione')]:
 d=read(i);xi=-np.log10(d['rmin']/.8)
 for ax,key in zip(axs[:2],['length','maxAbsK']):
  y=d[key] if key=='length' else d[key]/d[key][0]
  ax.plot(xi,y,color=col,label=tag,lw=2)
axs[0].legend(frameon=False,fontsize=9)
axs[1].set_yscale('log')
for ax,title,yl in zip(axs[:2],['Dimensione extra','Curvatura durante il collasso'],['Circonferenza / equilibrio','max |K| / max |K iniziale|']):
 ax.set(title=title,ylabel=yl,xlabel='Raggio minimo / raggio di riferimento')
 ax.set_xticks(-np.log10(np.array([.8,.4,.2,.1,.05,.02,.01])/.8),['0,8','0,4','0,2','0,1','0,05','0,02','0,01'])
d=read(324);ax=axs[2]
mask=d['tau']>7.56
ax.plot(d['tau'][mask],d['y1'][mask],label='y a un quarto di giro',color='#027869',lw=2)
ax.step(d['tau'][mask],d['wind'][mask],where='post',color='#b84925',label='Avvolgimento')
ax.axhline(0,color='#777777',lw=.8);ax.set(title='Perturbazione forte, caso 324',xlabel='Tempo proprio a u = 0',ylabel='Campo e numero di giri')
ax.legend(frameon=False,fontsize=9,loc='lower left')
for ax in axs:
 ax.spines[['right','top']].set_visible(False);ax.grid(alpha=.15)
fig.suptitle('ARCANA v0.3.83   •   Candidato B   •   257 nodi lungo la quinta dimensione',fontsize=14)
fig.savefig('collasso.png',dpi=180)
