from stress import *
from numpy.polynomial.legendre import leggauss
def run(name):
 n=int(name[1:].split('_')[0])
 frames=states(name)
 h,r,u,J,B=grid(n,.2);u=np.roll(u[0],n//2);u[:n//2]-=period
 node,weight=leggauss(20)
 rows=[]
 for j in [0,14,16,19,23,25,28]:
  R=[.8,1.,1.2,1.3];width=[.12,.06,.03,.015]
  pts=[(rr,z*w) for rr in R for w in width for z in node]
  v=frames[j]
  out=compute(v,n,pts)['slice'].reshape(len(R),len(width),len(node),-1)
  g=RectBivariateSpline(r[:len(v),0],u,np.roll(v[:,:,5],n//2,axis=1),kx=5,ky=5)
  for i,rr in enumerate(R):
   for k,w in enumerate(width):
    dz=weight*w*np.sqrt(g.ev(np.full_like(node,rr),w*node))
    S=dz@out[i,k]
    rows.append([j*.05,rr,w,dz.sum(),*S[3:9],S[10]/S[3],S[11]/S[3]])
 np.savetxt(root/(name+'_tube.csv'),rows,comments='',delimiter=',',header='t,r,halfWidthU,length,energy,pLong,pAng,pNormal,Twn,Twl,deficit,anisotropy')
if __name__=='__main__':
 for name in names:run(name)
