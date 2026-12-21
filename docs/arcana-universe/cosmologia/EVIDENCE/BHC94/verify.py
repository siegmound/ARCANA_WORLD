from stats94 import *
import matplotlib.pyplot as plt
b=take(a);z=b[b.t<=1.201];q=take(r);p=pd.read_csv('paths.csv')
assert len(q)==10 and q.tc.count()==6 and sum(q.tc<1.05)==5
assert max(abs(q.tc-take(r,256).tc).dropna())<2e-6
assert max(abs(q.tc-pd.read_csv('short.csv').tc).dropna())<1e-8
assert max(abs(take(r,192).tc-take(r,192,2).tc).dropna())<4e-7
assert z.err.max()<6e-5 and z.ricErr.max()<5e-5 and z.isotropy.max()<3e-9
assert z.res10.max()<.003 and z[z.t<=1.051].res30.max()<.01
assert z[z.t>0].theta3.max()<0 and z.volume3.min()>.23
assert (q.slope.dropna()<-1).all()
fig,ax=plt.subplots(1,3,figsize=(14.5,4.9),layout='constrained')
fig.suptitle('ARCANA    /    v0.3.94     •     Attraversamento del centro e contrazione locale',weight='bold',color='#17354c',fontsize=16)
c,g,o='#194c74','#067469','#a84924'
for i,x in enumerate([.02,.04,.06,.07,.075,.08]):
 w=p[np.isclose(p.r0,x)]
 assert w.R.min()<0 and w.R.max()>0 and w['lambda'].diff().dropna().min()>0
 col=plt.cm.viridis(.13+i*.135)
 ax[0].plot(w.t,w.R,color=col,lw=2)
 ax[0].scatter(q.tc.iloc[i],0,color=col,s=22,zorder=3)
ax[0].axhline(0,color='#273d53',lw=.8)
ax[0].set(title='Sei raggi entranti',ylabel='Raggio areale con segno')
ax[1].semilogy(z.t,z.K,color=c,lw=2.4,label='Equazioni di Einstein')
ax[1].semilogy(z.t[::2],z.Kdirect[::2],'o',mfc='white',mec=o,label='Derivate della metrica')
ax[1].set(title='Curvatura al centro',ylabel='Scalare di Kretschmann')
ax[1].legend(frameon=False,fontsize=9)
ax[2].plot(z.t,z.volume3,color=g,lw=2.5,label='Volume 3D relativo')
ax[2].plot(z.t,z.Ju,color=c,ls='--',label='Separazione nella direzione extra')
ax[2].set(title='Osservatori in caduta libera',ylabel='Valore relativo al tempo iniziale',ylim=(0,1.08))
ax[2].legend(frameon=False,loc='lower left',fontsize=8)
for u in ax:
 u.set(xlabel='Tempo armonico',xlim=(0,1.2));u.axvspan(1.05,1.2,color=o,alpha=.10)
 u.spines[['top','right']].set_visible(False);u.grid(alpha=.14)
fig.supxlabel('La fascia colorata indica il tratto in cui il controllo dei residui è limitato alla zona interna.',fontsize=10)
fig.savefig('centro.png',dpi=180)
print('OK')
