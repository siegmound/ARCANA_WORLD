from compare import *
import matplotlib.pyplot as plt
import csv
names=['n320_0_8','n256_0_8','n256_1_8']
states=[np.load(base/(name+'_stress.npz'))['data'] for name in names]
summary=[]
for i,key in enumerate(['x','phi','X']):
 a0=states[0][:,i,:639];s=(a0[:,:,0]>0)&(a0[:,:,1]>0)
 z=a0[s]
 for h in states:
  v=h[:,i,:639];assert np.array_equal(s,(v[:,:,0]>0)&(v[:,:,1]>0))
 assert len(z)==[24,1239,98][i]
 assert min(z[:,3])>0 and min(z[:,10])>0 and min(z[:,11])>0
 assert np.allclose(z[:,3]+z[:,5],z[:,10]) and np.allclose(z[:,4]-z[:,5],z[:,11])
 summary.append([key,len(z),*np.median(np.c_[z[:,10],z[:,11],abs(z[:,7])]/z[:,3,None],axis=0),min(z[:,10]/z[:,3]),min(z[:,11]/z[:,3])])
 if i==1:phi=z
with open(base/'summary.csv','w') as stream:
 w=csv.writer(stream);w.writerow('field count medianDeficit medianAnisotropy medianAbsFlux minDeficit minAnisotropy'.split());w.writerows(summary)
assert len(p)==712 and max(abs(p[:,1]-p[:,4]))<1e-8 and np.all(abs(delta)>10*error)
np.savetxt(base/'pairs.csv',np.c_[p,delta,error],delimiter=',',header='alpha0,phi0,v0,alpha1,phi1,v1,difference,numericalSpread',comments='')
for name in names[:2]:
 cross=read(name+'_cross.csv')
 assert len(cross)==1239 and np.max(abs(cross['direct']/cross['KG']-1))<6e-6
for name in names:
 tube=read(name+'_tube.csv');E=tube['energy'].reshape(-1,4)
 assert np.all(np.abs(E[:,3]/E[:,2]-.5)<.0004)
fig,ax=plt.subplots(1,3,figsize=(14.5,4.95),layout='constrained')
navy,teal,red='#183654','#067969','#b6482b'
for u in ax:
 u.grid(alpha=.18);u.spines[['top','right']].set_visible(False)
v=ax[0]
v.scatter(-p[:,0],-p[:,3],c=np.where(np.max(abs(p[:,[2,5]]),axis=1)<.9,teal,red),s=11,alpha=.6)
t=np.geomspace(min(-p[:,3])*.9,max(-p[:,0])*1.15,30)
v.plot(t,t,'--',color=navy,lw=1.2,label='Risposta invariata');v.legend(frameon=False)
v.set(xscale='log',yscale='log',title='Stesso livello di φ · 712 coppie',xlabel='|Risposta richiesta| iniziale',ylabel='|Risposta richiesta| dopo Δt = 0,05')
v=ax[1];t=np.arange(3)
for j,col,label in [(2,teal,'(ρ + pΩ) / ρ'),(3,navy,'(pL − pΩ) / ρ')]:v.bar(t+(j-2.5)*.34,[100*w[j] for w in summary],width=.33,color=col,label=label)
v.set_xticks(t,['x','φ','X']);v.set(title='Scarto dalla pura tensione',ylabel='Mediana percentuale',xlabel='Campo che definisce la superficie')
v.legend(frameon=False)
v=ax[2]
for radius,col in ((.8,red),(1.,teal),(1.2,navy)):
 z=a[(a['t']==.8)&(a['r']==radius)];v.plot(z['length'],z['energy'],'o-',c=col,label=f'r = {radius:g}'.replace('.',','))
v.set(xlim=(0,None),ylim=(0,None),xlabel='Spessore proprio sul cerchio',ylabel='Integrale della densità di energia',title='Strato intorno a u = 0 · t = 0,80');v.legend(frameon=False)
fig.suptitle('ARCANA v0.3.90    |    Risposta del Portal e stress dei campi profondi',fontsize=15)
fig.savefig(base/'portal.png',dpi=180)
