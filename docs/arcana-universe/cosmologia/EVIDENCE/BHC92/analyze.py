from evolve import *
import pandas as pd
def rows(fn):
 mode,P,N,H0=fn.stem.split('_');N=int(N);h=L/N
 f=np.load(fn)
 for t,(q,p),err in zip(f['t'],f['s'],f['c']):
  A,B,x,y=q[:4];H,G,u,v=p[:4]
  a,b,c,d=D(q[:4],h)
  X=x*x+y*y
  w=np.exp(B)*h;ell=w.sum()
  rho=.5*np.exp(-2*B)*(u*u+v*v+c*c+d*d)+X*(9+X*(8*X-16.5))+.5*y*y-.5
  peaks=np.where((rho>np.roll(rho,1))&(rho>=np.roll(rho,-1)))[0]
  z=x+1j*y;step=np.angle(np.roll(z,-1)*np.conj(z))
  winding=step.sum()/(2*np.pi) if abs(step).max()<2.8 and abs(z).min()>1e-4 else np.nan
  i=np.where((x<0)!=(np.roll(x,-1)<0))[0];j=(i+1)%N
  frac=x[i]/(x[i]-x[j])
  def at(F):return F[i]*(1-frac)+F[j]*frac
  vel=-at(u)/np.where(abs(at(c))>1e-10,at(c),np.nan)
  ok=abs(vel)<1
  theta=(3*np.exp(-at(B))*(at(H)+vel*at(a)))[ok]/np.sqrt(1-vel[ok]**2)
  coord=np.cumsum(w)-w
  dist=abs((coord[:,None]-(coord[i]+frac*w[i])+ell/2)%ell-ell/2)
  sep=dist[i[0],1] if len(i)==2 else np.nan
  if len(i)==2:
   delta=np.diff(coord[i]+frac*w[i])[0];sep=min(delta,ell-delta)
  near=dist.min(1)<.5 if len(i) else np.zeros(N,bool)
  def probe(l):
   F=np.exp(3*A-B)*np.sum(p[l:l+2]**2+D(q[l:l+2],h)**2+np.exp(2*B)*(l/2+.5*X)*q[l:l+2]**2,axis=0)
   F/=np.average(F,weights=w)
   return 1/np.average(F*F,weights=w),np.average(F[near],weights=w[near]) if near.any() else np.nan
  ep,rp=probe(4);ea,ra=probe(6)
  yield [mode,float(P),N,float(H0),t,*err,ell,len(i),ok.sum(),sep,np.max(dist[peaks].min(0)) if len(i)*len(peaks) else np.nan,winding,abs(z).min(),abs(z-1).min(),abs(z+1).min(),np.max(H+abs(a)),min(theta,default=np.nan),max(theta,default=np.nan),ep,rp,ea,ra,x.min(),x.max(),min(abs(at(y)),default=np.nan)]
if __name__=='__main__':
 df=pd.DataFrame([r for f in sorted(Path('.').glob('*_*_*_*.npz')) for r in rows(f)],columns='mode P N H0 t ham mom length zeros timelike sep peakdist winding minR plus minus nullmax low high phiFrac phiRatio aFrac aRatio xmin xmax coreY'.split())
 df.to_csv('results.csv',index=False)
