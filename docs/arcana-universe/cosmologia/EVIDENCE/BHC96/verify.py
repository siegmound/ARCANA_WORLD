from pathlib import Path
import os,numpy as np,pandas as pd
import matplotlib.pyplot as plt
os.chdir(Path(__file__).parent)
names=['n320_0_8','n256_0_8','n256_1_8']
s=[pd.read_csv(x+'_area.csv') for x in names]
a=s[0]
rows=[];valid=np.ones(1600,bool);data=[]
for name,b in zip(names,s):
 assert (b.trap<0).sum()==597 and b.anti.max()<-.23
 assert abs(b.trap-a.trap).max()<2e-5
 f=np.load('flow_'+name+'_40_3_0.48.npz')['frames']
 valid&=(np.hypot(f[:,:,0],f[:,:,1])>.75).all(0)&(abs(f[:,:,:2])<1.38).all((0,2))&(f[:,:,11]>0).all(0)
 data.append(f)
assert valid.sum()==1162
for name,f in zip(names,data):
 x=f[:,valid];assert np.diff(x[:,:,3:5],axis=0).max()<0
 for i,y in enumerate(x):
  rows.append([name,i*.05,len(y),*np.quantile(y[:,3],[0,.5,1]),*np.quantile(y[:,4],[0,.5,1]),(y[:,5]<0).sum(),min(y[:,2]),max(y[:,2])])
pd.DataFrame(rows,columns='run t count minV3 medianV3 maxV3 minV4 medianV4 maxV4 negativeRic tauMin tauMax'.split()).to_csv('periphery.csv',index=False)
q=pd.read_csv('n320_0_8_check.csv')
assert max(abs(q.rate1-q.rate2))<1e-6
for _,z in q.iterrows():
 v=a[np.isclose(a.t,z.t)&np.isclose(a.radius,z.radius)].iloc[0]
 k='Out' if z.sign==1 else 'In'
 if v['min'+k]*v['max'+k]>0:assert z.rate1*v['max'+k]>0
c=pd.read_csv('central.csv');p=c[c.run=='b256_20_1_1'];assert abs(p.tau.max()-.651352)<2e-6
d=pd.read_csv('speeds.csv');assert d[d.t<=1.351].maxInward.max()<.11
mod=pd.read_csv('models.csv');tab=mod[mod.run=='b256_20_1_1'].pivot(index=['start','end'],columns='model',values='testErr')
assert (tab.power4corr<tab['smooth0.02']).any() and (tab.power4corr>tab['smooth0.02']).any()
print('corrected wins',sum(tab.power4corr<tab['smooth0.02']))
fig,ax=plt.subplots(1,3,figsize=(15,5.1),layout='constrained')
fig.suptitle('ARCANA    /    v0.3.96     •     Luce, volume periferico e curvatura centrale',weight='bold',color='#17354c',fontsize=16)
blue,green,red='#194c74','#067469','#a84924'
t=np.arange(29)*.05
for r,col in zip([.76,.90,1.05],[red,green,blue]):
 b=a[np.isclose(a.radius,r)]
 ax[0].plot(t,b.trap,label='ρ = '+str(r).replace('.',','),color=col,lw=2)
ax[0].axhline(0,color='black',lw=1)
ax[0].set(title='Sfere chiuse in 5D',xlabel='Tempo armonico',ylabel='Massimo delle due espansioni luminose')
ax[0].legend(frameon=False,fontsize=9)
x=data[0][:,valid,3]
ax[1].fill_between(t,x.min(1),x.max(1),color=green,alpha=.16,label='Intervallo su 1.162 traiettorie')
ax[1].plot(t,np.median(x,axis=1),color=green,lw=2,label='Mediana')
ax[1].set(title='Caduta libera in periferia',xlabel='Tempo armonico',ylabel='Volume 3D relativo')
ax[1].legend(frameon=False,fontsize=9,loc='lower left')
ax[2].semilogy(p.tau,p.K,color=blue,lw=2.2)
ax[2].scatter(p.tau,p.K,s=12,color=blue)
ax[2].axvspan(.606827,.651353,color=red,alpha=.14,label='Solo controllo interno')
ax[2].set(title='Nucleo con raffinamento locale',xlabel='Tempo proprio centrale',ylabel='Scalare di Kretschmann')
ax[2].legend(frameon=False,fontsize=9,loc='upper left')
for u in ax:u.grid(alpha=.14);u.spines[['top','right']].set_visible(False)
fig.supxlabel('A sinistra, valori negativi indicano entrambe le espansioni negative su tutta la superficie campionata.',fontsize=10)
fig.savefig('causalita.png',dpi=180)
