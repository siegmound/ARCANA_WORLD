import os
for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[var]='1'
import model,spectrum,csv
from model import *
import matplotlib.pyplot as plt
rows=list(csv.DictReader(open('backgrounds.csv')))
assert len(rows)==30 and len(list(csv.DictReader(open('search.csv'))))==48
fig,axes=plt.subplots(1,3,figsize=(14,4.7),layout='constrained')
blue,teal,red='#264975','#007868','#ba4824'
with open('finite.csv','w') as stream:
 w=csv.writer(stream);w.writerow('k lambda q relative_length deltaV quadratic relative_error'.split())
 for k,color in [(12,blue),(.01,teal)]:
  model.k=spectrum.k=k
  sol=solve(8,-2,1.,2e-8)
  n=193;L=4*np.exp(sol.p[0]);z=L*np.arange(n)/n
  x,y,v,t,A,B=profile(sol,n)
  masses,*_,modes=spectrum.spec(sol,8,-2,n)
  s,p,r=modes[:,0].reshape(3,n)/modes[0,0]
  der=lambda q:np.fft.ifft(np.fft.fft(q)*2j*np.pi*np.fft.fftfreq(n,1/n)/L).real
  kinetic=L*np.mean(np.exp(2*A)*(6/k*s*s+p*p+r*r))
  def V(q):
   U=fields(x+q*p,y+q*r,8)[0]-2
   return L*np.mean(np.exp(4*A)*(np.exp(2*q*s)*U+np.exp(6*q*s)*(.5*((v+q*der(p))**2+(t+q*der(r))**2)-6/k*(B+q*der(s))**2)))
  h=.0001
  assert abs((V(h)+V(-h)-2*V(0))/(h*h*kinetic*masses[0])-1)<1e-5
  assert abs((V(h)-V(-h))/(2*h*kinetic*masses[0]))<1e-6
  xs=[];ys=[]
  for q in np.linspace(-.04,.04,81):
   length=np.mean(np.exp(-2*s*q))
   delta=V(q)-V(0);quad=.5*kinetic*masses[0]*q*q
   xs.append(length);ys.append(delta/abs(V(0)))
   w.writerow([k,-2,q,length,delta,quad,(delta-quad)/quad if quad else ''])
  axes[1].plot(xs,ys,color=color,label='k = '+str(k).replace('.',','))
  if k==12:
   axes[0].plot(z/L,x,label='x',color=blue);axes[0].plot(z/L,y,label='y',color=red)
   axes[0].plot(z/L,np.exp(A)-1,label='exp(A) − 1',color=teal)
for k,marker,color in [(12,'o',blue),(.01,'s',teal)]:
 a=[r for r in rows if float(r['k'])==k]
 axes[2].plot([-float(r['lam']) for r in a],[float(r['hierarchy']) for r in a],marker=marker,color=color,label='k = '+str(k).replace('.',','))
axes[2].set_yscale('log');axes[2].axhline(1,ls='--',lw=1,color='#656567')
for ax,title,xlabel,ylabel in zip(axes,['Profilo periodico, k = 12','Deformazione lungo il primo modo','Separazione delle scale'],['Frazione di giro','Lunghezza / equilibrio','−λ'],['Campi e deformazione','ΔV / |V₀|','Massa KK × raggio AdS']):
 ax.set(title=title,xlabel=xlabel,ylabel=ylabel);ax.grid(alpha=.18);ax.legend(frameon=False,fontsize=9);ax.spines[['top','right']].set_visible(False)
fig.suptitle('ARCANA v0.3.82   •   γ = 8   •   λ = −2 nei primi due pannelli',fontsize=14)
fig.savefig('radion.png',dpi=180)
