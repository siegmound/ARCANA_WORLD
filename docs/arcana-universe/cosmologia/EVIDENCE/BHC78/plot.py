from audit import *
import matplotlib.pyplot as plt
fig,(a,b)=plt.subplots(1,2,figsize=(11,4.6),layout='constrained')
x=np.linspace(0,1.08,300)
for g,col in [(.75,'#008779'),(1,'#234687'),(8,'#be4d1f')]:
 d=valid(read(f'flow_{g}_640.csv'))
 a.plot(x,2*x**2-2.5*x**4+x**6+(g-1)*x**2*(1-x**2)**2,color=col,label=f'γ = {g}')
 b.plot(d['tau'],d['core'],color=col,lw=2,label=f'γ = {g}')
a.set(title='Stesso minimo, barriera diversa',xlabel='Campo x',ylabel='Potenziale U')
b.axhline(1/np.sqrt(1.25),ls='--',color='#525660',label='Soglia')
b.set(title='Nucleo preparato con flusso, griglia 640',xlabel='Tempo proprio centrale τ',ylabel='Raggio connesso / L')
for ax in [a,b]:
 ax.legend(frameon=False);ax.grid(alpha=.15);ax.spines[['top','right']].set_visible(False)
fig.savefig('confronto.png',dpi=180)
