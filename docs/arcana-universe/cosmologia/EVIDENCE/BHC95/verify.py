from analyze import *
import matplotlib.pyplot as plt
a=pd.read_csv('tracks.csv');b=pd.read_csv('matched.csv');v=pd.read_csv('vertices.csv')
b['tau']=b.tau.round(6)
q=b[b.domain=='wide'].pivot(index='tau',columns='run',values='K')
assert len(a.groupby(['run','domain']))==24
assert (a.V4>0).all() and (a[a.t>0].theta3<0).all()
assert (q.alt256/q.ref256-1).dropna().abs().max()<3e-5
assert (q.harmAMR/q.ref256-1).dropna().abs().max()<.001
assert (a[a.domain=='wide'].res30<=.01).all() and (a[a.domain=='inner'].res10<=.01).all()
assert (v[v.startTau==0].turnTau-.624855).abs().max()<6e-6
assert (v[v.startTau>=.3].turnTau.isna()).all()
for tag in ('altAMR','harmAMR'):
 assert list(pd.read_csv(tag+'_events.csv').Nnew)==[192,256]
def series(n,domain='inner'):return a[(a.run==n)&(a.domain==domain)]
p=series('patch256_26');assert p.t.max()==1.35
assert abs(p.K.iloc[-1]/series('patch256_20').K.iloc[-1]-1)<1e-6
assert max(abs(p.Kdirect/p.K-1))<.001
fig,ax=plt.subplots(1,3,figsize=(14.5,5),layout='constrained')
fig.suptitle('ARCANA    /    v0.3.95      •      Curvatura e focalizzazione al centro',weight='bold',color='#17354c',fontsize=16)
c,g,o='#194c74','#067469','#a84924'
for i,n,col,lab in [(0,'ref256',c,'Armonica'),(1,'alt256',o,'Sorgente negativa'),(2,'reverse192',g,'Sorgente positiva')]:
 z=series(n,'wide')
 ax[0].semilogy(z.t,z.K,color=col,label=lab,lw=2)
 ax[1].semilogy(z.tau,z.K,color=col,lw=2,ls=['-','--',':'][i])
ax[0].set(title='Tre scelte di coordinate',xlabel='Tempo coordinato',ylabel='Scalare di Kretschmann')
ax[0].legend(frameon=False,fontsize=9)
ax[1].set(title='Confronto sullo stesso orologio',xlabel='Tempo proprio centrale',ylabel='Scalare di Kretschmann')
ax[1].semilogy(p.tau,p.K,color='#58536b',lw=1,marker='o',ms=3,mfc='white',label='Serie con griglia locale',zorder=1)
ax[1].legend(frameon=False,fontsize=9)
ax[2].plot(p.tau,p.V4,color=c,lw=2.2,label='Inizialmente a riposo')
ax[2].plot(p.tau,p.vertexV/p.vertexV.max(),color=g,lw=2.2,label='Da un punto, diviso per il massimo')
ax[2].axvline(.624855,color=o,ls='--',lw=1.3)
ax[2].set(title='Volume in quattro direzioni spaziali',xlabel='Tempo proprio centrale',ylabel='Volume normalizzato',ylim=(-.02,1.08))
ax[2].legend(frameon=False,fontsize=8,loc='center left',bbox_to_anchor=(0,.32))
for j,u in enumerate(ax):
 u.spines[['top','right']].set_visible(False);u.grid(alpha=.14)
 if j>0:u.axvspan(.606827,.651353,color=o,alpha=.12);u.set_xlim(0,.66)
fig.supxlabel('La fascia indica il tratto oltre il miglior controllo sulla regione ampia. La linea tratteggiata segna il massimo del fascio emesso a τ = 0.',fontsize=10)
fig.savefig('focalizzazione.png',dpi=180)
print('OK')
