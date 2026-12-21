from initial import *
from scipy.optimize import root
from scipy.interpolate import RectBivariateSpline
import matplotlib.pyplot as plt
import csv
read=lambda f:np.genfromtxt(f,names=True,delimiter=',')
def zero(n,t):
 v=np.load(f'n{n}_c8_f1_full{t}.npy');h=period/n
 W=v[:,:,4]+1j*v[:,:,5]
 angle=lambda w:np.angle(w)
 loop=angle(np.roll(W,-1,axis=1)/W).sum(axis=1)/(2*np.pi)
 print(n,t,loop[0],loop[-1])
 edges=angle(W[1:]/W[:-1]);cross=angle(np.roll(W,-1,axis=1)/W)
 defect=np.rint((edges+cross[1:]-np.roll(edges,-1,axis=1)-cross[:-1])/(2*np.pi))
 ints=[RectBivariateSpline((np.arange(len(v))+.5)*h,(np.arange(n)-n//2)*h,np.roll(v[:,:,j],n//2,axis=1)) for j in [4,5]]
 for i,j in zip(*np.where(defect)):
  xy=[(i+1)*h,((j+n//2)%n-n//2+.5)*h]
  sol=root(lambda z:[float(f.ev(*z)) for f in ints],xy)
  assert sol.success and max(abs(sol.fun))<1e-8 and max(abs(sol.x-xy))<h
  yield [n,t/10,i,j,*sol.x,defect[i,j],loop[0],loop[-1]]
with open('zeros.csv','w') as stream:
 wri=csv.writer(stream);wri.writerow('N t i j r u charge near outer'.split())
 for n in [384,512]:
  for t in (4,5):wri.writerows(zero(n,t))
d=read('results.csv');raw=read('unfiltered.csv')
with open('validity.csv','w') as stream:
 wr=csv.writer(stream);wr.writerow('filter N c fine last firstTrapped'.split())
 for typ,tbl in [('on',d),('off',raw)]:
  for N,c,fine in sorted(set(zip(tbl['N'],tbl['c'],tbl['fine']))):
   r=tbl[(tbl['N']==N)&(tbl['c']==c)&(tbl['fine']==fine)]
   good=r[np.logical_and.accumulate((r['ham']<.01)&(r['mom']<.01)&(r['detMin']>0))]
   a=good['t'][good['bothMax']<-.01]
   wr.writerow([typ,int(N),int(c),int(fine),good['t'][-1] if good.size else '',a[0] if a.size else ''])
s=read('mots.csv');s=s[(s['N']==512)&(s['modes']==16)]
assert max(s['residual'])<.001 and max(s['inMax'])<0
r=d[(d['N']==512)&(d['c']==8)&(d['t']<=.5)]
assert np.all(r['ham']<.01) and np.all(r['mom']<.01)
assert r[0]['minOut']>0 and max(r[1:]['fixedBoth'])<0
for f in ['WeylAbs','Kabs','length']:
 print(f,r[-1][f]/r[0][f])
fig,axs=plt.subplots(1,3,figsize=(14,4.7),layout='constrained')
blue,teal,red='#244b75','#087568','#b34a2b'
ax=axs[0]
for j,col in [(1,blue),(5,red)]:
 for tag,ls in [('inner','--'),('outer','-')]:
  c=np.loadtxt(f'shape512_{j}_{tag}.txt')
  t=np.linspace(0,np.pi,401);rho=c@np.cos(2*np.arange(len(c))[:,None]*t)
  ax.plot(rho*np.cos(t),rho*np.sin(t),ls,c=col,label='t = 0,'+str(j) if tag=='outer' else None)
ax.set(xlabel='Coordinata extra u',ylabel='Coordinata radiale r',title='Superfici marginali in sezione',aspect='equal');ax.legend(frameon=False,ncol=2,loc='upper center',bbox_to_anchor=(.5,0))
for i,(key,title) in enumerate([('Kabs','Curvatura rispetto al dato iniziale'),('length','Circonferenza sul primo anello')],1):
 ax=axs[i]
 for a,col,label in ([(key,blue,'Kretschmann'),('WeylAbs',teal,'Weyl al quadrato')] if i==1 else [(key,blue,'N = 512')]):
  for n,ls in [(384,':'),(512,'-')]:
   f=d[(d['N']==n)&(d['t']<=.5)&(d['c']==8)]
   ax.plot(f['t'],f[a]/(f[a][0] if i==1 else 1),ls,marker='o' if n==512 else None,c=col,label=label if n==512 else None)
 ax.set(title=title,xlabel='Tempo proprio t',ylabel='Massimo relativo' if i==1 else 'Lunghezza / fondo')
 if i==1:ax.set_yscale('log');ax.legend(frameon=False)
for ax in axs:ax.grid(alpha=.15);ax.spines[['top','right']].set_visible(False)
fig.suptitle('ARCANA v0.3.84   •   Impulso localizzato sul candidato B   •   c = 8',fontsize=14)
fig.savefig('localized.png',dpi=180)
