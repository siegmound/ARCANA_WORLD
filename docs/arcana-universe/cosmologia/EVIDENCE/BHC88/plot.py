import numpy as np
import matplotlib.pyplot as plt
fig,axes=plt.subplots(1,3,figsize=(14.5,4.9),layout='constrained')
blue,teal,red='#183654','#067969','#b6482b'
a=np.load('original.npz');A=a['history'];d=a['budget'];t=np.arange(len(A))*.05
for ax in axes:
 ax.grid(alpha=.16);ax.spines[['top','right']].set_visible(False)
for ax in axes[:2]:
 ax.axvline(.95,ls='--',color='grey',lw=1);ax.set_xlabel('Tempo armonico t')
ax=axes[0]
for k,col,label in [(3,teal,'Volume ordinario 3D'),(4,blue,'Volume spaziale 4D')]:
 v=A[:,:,k];ax.plot(t,np.median(v,axis=1),color=col,lw=2.2,label=label)
 ax.fill_between(t,v.min(1),v.max(1),color=col,alpha=.11)
ax.legend(frameon=False,loc='lower left');ax.set_title('Volumi residui · 84 traiettorie');ax.set_ylim(.6,1.03)
ax=axes[1]
for k,col,label in [(3,red,'Taglio'),(2,blue,'Ricci netto'),(4,teal,'Espansione al quadrato / 4')]:
 ax.plot(t,np.median(d[:,:,k],axis=1),color=col,lw=2.5,label=label)
ax.set_title('Contributi integrati alla contrazione');ax.legend(frameon=False,fontsize=9)
ax=axes[2];z=np.genfromtxt('outer_planes.csv',names=True,delimiter=',')
for positive,col,lab in [(False,blue,'Massimo 3D ≤ 0'),(True,red,'Massimo 3D > 0')]:
 m=(z['best320']>0)==positive;ax.scatter(z['u0'][m],z['r0'][m],s=13,c=col,label=lab)
ax.set_xlabel('Coordinata extra iniziale');ax.set_ylabel('Raggio iniziale');ax.legend(loc='lower left',frameon=False,fontsize=9)
ax.set_title('Piano 3D più favorevole · t = 1,40')
fig.suptitle('ARCANA v0.3.88    |    Candidato B    |    Contrazione e deformazione periferica',fontsize=15)
fig.savefig('periferia.png',dpi=180)
