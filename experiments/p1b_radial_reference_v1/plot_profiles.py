import csv,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from acquire import ROOT
out=ROOT/'figures';out.mkdir(exist_ok=False);fig,axes=plt.subplots(2,2,figsize=(11,8),layout='constrained')
for name,color in [('MgSi','tab:blue'),('MgFeSi','tab:orange')]:
 rows=list(csv.DictReader((ROOT/'annotated_profiles01'/(name+'.csv')).open()));x=np.array([float(r['r_m']) for r in rows])/1000
 for ax,key,factor in zip(axes.flat,['rho','P_Pa','g_m_s2','m_kg'],[1e-3,1e-9,1.,1e-24]):ax.plot(x,np.array([float(r[key]) for r in rows])*factor,label=name+' — chiusura R/g fallita',color=color)
for name,style in [('PREM_QL6_no_ocean','--'),('REM1D',':')]:
 a=np.loadtxt(ROOT/'earth_controls01'/(name+'_SI.csv'),delimiter=',',skiprows=1);x=a[:,0]/1000;axes[0,0].plot(x,a[:,1]/1000,style,c='black',label=name);axes[0,1].plot(x,a[:,2]/1e9,style,c='black',label=name)
 if np.isfinite(a[:,3]).all():axes[1,0].plot(x,a[:,3],style,c='black',label=name)
for ax,ylabel in zip(axes.flat,['Densità [g/cm³]','Pressione assoluta [GPa]','Gravità [m/s²]','Massa interna [10²⁴ kg]']):ax.set(xlabel='Raggio [km]',ylabel=ylabel);ax.grid(alpha=.25);ax.axvline(6371,c='gray',lw=.6)
axes[0,0].legend(fontsize=7);fig.suptitle('P1-B: prototipi statici ridotti respinti come interno ARCANA\nT = 1000 K condizionale; nessuna assegnazione canonica')
fig.savefig(out/'radial_diagnostics.png',dpi=180);fig.savefig(out/'radial_diagnostics.pdf');plt.close(fig)
