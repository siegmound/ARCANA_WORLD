from test import *
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from scipy.integrate import cumulative_simpson
from matplotlib.ticker import PercentFormatter
fig,axs=plt.subplots(1,3,figsize=(14.5,5.25),layout='constrained')
x,a=data('g320_0.35_8_1_48')
integ=np.array([cumulative_simpson(s[:,5],x=s[:,2],initial=0)[-1] for s in a.transpose(1,0,2)])
fig.suptitle('ARCANA v0.3.87    |    Caduta libera in 5D al tempo armonico t = 0,95',fontsize=15)
for i,(v,title) in enumerate([(a[-1,:,4],'Volume locale residuo'),(a[-1,:,5],'Ricci lungo la geodetica'),(integ,'Ricci integrato nel tempo proprio')]):
 ax=axs[i];ax.set_title(title,fontsize=12)
 if i==1:
  norm=TwoSlopeNorm(0,vmin=-.07,vmax=50)
  im=ax.imshow(v.reshape(48,48),extent=(0,.84,0,.84),origin='lower',norm=norm,cmap='RdBu',interpolation='nearest')
  ax.contour(x[:,1].reshape(48,48),x[:,0].reshape(48,48),v.reshape(48,48),levels=[0],colors='black',linewidths=.8)
 else:im=ax.imshow(v.reshape(48,48),extent=(0,.84,0,.84),origin='lower',vmin=0,vmax=1 if i==0 else None,cmap='viridis' if i==0 else 'magma',interpolation='nearest')
 t=np.linspace(0,np.pi/2,120)
 ax.plot(.51*np.cos(t),.51*np.sin(t),ls='--',color='white',lw=1.6)
 cb=fig.colorbar(im,ax=ax,orientation='horizontal',pad=.04,shrink=.9)
 if i==0:cb.ax.xaxis.set_major_formatter(PercentFormatter(1))
 if i==1:cb.set_ticks([-.06,-.03,0,20,40])
 ax.set_xlabel('Coordinata extra iniziale u₀')
 if not i:ax.set_ylabel('Raggio iniziale r₀')
fig.savefig('regioni.png',dpi=180)
