from stats91 import *
import matplotlib.pyplot as plt
a=read('walls')
for tag,i in [('broad','m0'),('narrow','m1')]:
 q=a[(a['branch']==tag)&(a['L']==16)]
 assert max(q['stress'])<1e-8
 assert abs((4*q[i][-1]-q[i][-2])/3)<1e-5
assert max(a['m0'][a['branch']=='narrow'])< -10
s=read('circle_checks')
assert max(abs(s['sumrule']-s['h']))<1e-10
d=read('n320_0_8_wall')
for name in ['n320_0_8','n256_0_8','n256_1_8']:
 b=read(name+'_wall')
 assert len(b)==319 and min(b['norm2'])>.90
 assert max(b['theta'][11:])<0 and max(abs(b['theta']-d['theta']))<1e-6
 assert max(max(b[k]) for k in ['H','M','GH'])<.01
p=read('pulse')
assert max(p['maxShift'][p['branch']=='broad'])<.1
fig,ax=plt.subplots(1,3,figsize=(15,5.1),layout='constrained')
navy,green,red='#183654','#067969','#b6482b'
for u in ax:
 u.grid(alpha=.16);u.spines[['top','right']].set_visible(False)
for tag,title,c in [('broad','Larga',green),('narrow','Stretta',red)]:
 q=read(tag);ax[0].plot(q['z'],q['rho'],label=title,color=c,lw=2.3)
 v=p[(p['branch']==tag)&(p['h']==.01)]
 for e,l in [(.05,'-'),(-.05,'--')]:
  s=v[v['perturb']==e];ax[1].plot(s['time'],s['y0'],l,c=c,lw=2,label=title+(' +0,05' if e>0 else ' −0,05'))
ax[0].set(xlim=(-4,4),xlabel='Distanza trasversale z',ylabel='Densità di energia in eccesso',title='Pareti isolate');ax[0].legend(frameon=False)
ax[1].set(xlabel='Tempo del test piano',ylabel='Campo y al centro',title='Risposta alle perturbazioni');ax[1].legend(frameon=False,ncol=2,fontsize=8,loc='lower center',bbox_to_anchor=(.5,.15))
V=d['theta'].reshape(-1,11);t=d['t'][::11]
ax[2].fill_between(t,V.min(1),V.max(1),color=navy,alpha=.15,label='Intervallo fra 11 raggi')
ax[2].plot(t,np.median(V,axis=1),c=navy,label='Mediana',lw=2.4);ax[2].axhline(0,color='grey',lw=.8)
ax[2].legend(frameon=False);ax[2].set(title='Parete sul cerchio durante il collasso',xlabel='Tempo armonico t',ylabel='Espansione indotta θ₃')
fig.suptitle('ARCANA v0.3.91    |    Pareti del Settore Profondo · candidato B',fontsize=15)
fig.savefig('pareti.png',dpi=180)
print('OK')
