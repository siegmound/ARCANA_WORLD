from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import csv
root=Path(__file__).parent.resolve()
src=root.parent/('BHC88' if (root.parent/'BHC88').exists() else 'v88')
names=['n320_0_8','n256_0_8','n256_1_8']
def read(p):return np.genfromtxt(p,delimiter=',',names=True,dtype=None,encoding='utf8')
sl=[np.load(root/f'slice_{name}.npy') for name in names]
a=sl[0];time=.05*np.arange(len(a));ok=a[:,:,1]>=np.where(time[:,None]<=1.25,.60,.75)
ok=np.logical_and.accumulate(ok,axis=0)
assert np.all(np.diff(a[:,:,5],axis=0)[ok[1:]]<0)
for b in sl[1:]:print('delta slice',np.max(abs(a[:,:,3]-b[:,:,3])[ok]))
rise=(np.diff(a[:,:,3],axis=0)>0)&ok[1:];fall=(np.diff(a[:,:,7],axis=0)<0)&ok[1:]
print('growth while 4 contracts',np.sum(np.any(rise&fall,axis=0)), 'rise unique',np.sum(np.any(rise,axis=0)), 'J4 max step',np.max(np.diff(a[:,:,7],axis=0)[ok[1:]]))
print('max J',np.max(a[:,:,3][ok]), 'max A radial at peak',a[23,-1,3]/a[23,-1,5]**2)
with open(root/'slice.csv','w') as stream:
 w=csv.writer(stream);w.writerow('t r0 r tau J3 u angular compact J4 radial'.split())
 for j in range(len(a)):
  for row in a[j,ok[j]]:w.writerow([time[j],*row,row[3]/row[5]**2])
for name in names:
 d=read(root/(name+'_zeros.csv'))
 d=d[(d['t']<=1.25)|(np.hypot(d['r'],d['u'])>.75)]
 print('zeros',name,len(d),max(d['norm2']))
 assert max(d['norm2'])<0
p=read(src/'outer_planes.csv');select=p['best320']>0
data=[np.load(root/(name+'_levels.npz'))['data'] for name in names]
assert np.allclose(np.load(root/'n320_0_8_levels.npz')['labels'],np.c_[p['r0'],p['u0']])
with open(root/'counts.csv','w') as stream:
 w=csv.writer(stream);w.writerow('t field number timelike positiveVolume allPositive robustAllPositive'.split())
 for j in range(29):
  for i,key in enumerate(['x','y','phi','X','phase']):
   for pick in [np.ones(len(select),bool),select]:
    vals=[z[j,i,:639][pick] for z in data]
    v=vals[0];allpos=[(z[:,4]>0)&(z[:,5]>0) for z in vals]
    w.writerow([time[j],key,sum(pick),sum(v[:,2]>0),sum(v[:,6]>0),sum(allpos[0]),sum(np.logical_and.reduce(allpos))])
for kind in ['track','trace']:
 d=read(root/f'{kind}_n320_0_8_4.csv')
 for name in names[:2]:
  b=read(root/f'{kind}_{name}_2.csv')
  for key in ['start','index','field','exit','last']:assert np.array_equal(d[key],b[key])
 print(kind,len(d),d['maxDrift'].max(),d['tau'].max())
 assert np.all(d['exit']>0)
m=read(root/'modes_n320_0_8.csv')
print('mode range',min(m['participation']),max(m['participation']),min(m['gap']),max(m['residual']))
for name in names[1:]:
 b=read(root/f'modes_{name}.csv');print(max(abs(m['participation']-b['participation'])))
fig,axes=plt.subplots(1,3,figsize=(14.5,4.9),layout='constrained')
navy,green,red='#183654','#067969','#b6482b'
z=a[:,-1];t=z[:,2]
for ax in axes:
 ax.grid(alpha=.18);ax.spines[['top','right']].set_visible(False)
for ax in axes[:2]:
 ax.set_xlabel('Tempo proprio τ');ax.axhline(1,color='grey',lw=.8);ax.axvline(t[23],ls='--',color='grey',lw=1)
ax=axes[0]
ax.plot(t,z[:,3],color=green,lw=2.5,label='3D sulla superficie')
ax.plot(t,z[:,7],color=navy,lw=2.5,label='4D nel bulk')
ax.plot(t[23],z[23,3],'o',color=green);ax.annotate('+2,13%',(t[23],z[23,3]),xytext=(-48,8),textcoords='offset points',color=green)
ax.set_ylim(.77,1.065);ax.set_title('Volume relativo · r₀ = 1,30');ax.legend(frameon=False,loc='lower left')
ax=axes[1]
for v,col,label in [(z[:,3]/z[:,5]**2,red,'Radiale'),(z[:,5],green,'Angolari (entrambe)'),(z[:,6],navy,'Extra')]:
 ax.plot(t,v,color=col,label=label,lw=2,ls='--' if label=='Extra' else '-')
ax.legend(frameon=False);ax.set_title('Lunghezze relative · r₀ = 1,30')
ax=axes[2]
for rr,col in zip([.8,1,1.2],[red,green,navy]):
 q=m[m['r']==rr];ax.plot(q['t'],q['participation'],marker='o',ms=4,color=col,label=f'r = {rr:g}'.replace('.',','))
ax.set_title('Frazione efficace del cerchio · modo a');ax.set_ylim(0,1.05);ax.set_xlabel('Tempo armonico t');ax.legend(frameon=False)
fig.suptitle('ARCANA v0.3.89    |    Superficie di riflessione e localizzazione trasversale',fontsize=15)
fig.savefig(root/'brane.png',dpi=180)
