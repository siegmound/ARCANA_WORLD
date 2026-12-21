from initial import *
from scipy.ndimage import map_coordinates
def parts(state,r,J,B):
 n=state.shape[1];m=len(state);h=period/n
 y=state[:m].transpose(2,0,1)
 def D(q,a,odd=False):
  if a==0:
   p=np.concatenate([q[:2][::-1]*(-1 if odd else 1),q,q[-2:]],axis=0)
   return (p[:-4]-8*p[1:-3]+8*p[3:-1]-p[4:])/(12*h*J)
  return (np.roll(q,2,axis=1)-8*np.roll(q,1,axis=1)+8*np.roll(q,-1,axis=1)-np.roll(q,-2,axis=1))/(12*h*B)
 d=np.array([[D(q,a,i in (1,9)) for i,q in enumerate(y[:12])] for a in range(2)])
 det=y[0]*y[2]-y[1]**2
 g=np.array([[y[0],y[1]],[y[1],y[2]]])
 inv=np.array([[y[2],-y[1]],[-y[1],y[0]]])/det
 P=np.array([[y[8],y[9]],[y[9],y[10]]])
 H=y[11];ix=range(2)
 G=np.array([[[.5*sum(inv[l,s]*(d[a,b+s]+d[b,a+s]-d[s,a+b]) for s in ix) for b in ix] for a in ix]for l in ix])
 z=d[:,3].copy();z[0]+=1/r
 return y,r,h,D,d,g,inv,P,H,G,z,det
def diagnostic(parts):
 y,r,h,D,d,g,inv,P,H,G,z,det=parts;ix=range(2)
 def dot(u,v):return sum(u[a]*inv[a,b]*v[b] for a in ix for b in ix)
 def tr(M):return (M*inv).sum(axis=(0,1))
 def norm(M):return tr(M)**2-2*(M[0,0]*M[1,1]-M[0,1]**2)/det
 K2=(D(d[0,1],1)-.5*(D(d[0,2],0,True)+D(d[1,0],1))+sum(g[a,b]*(G[a,0,1]*G[b,0,1]-G[a,0,0]*G[b,1,1]) for a in ix for b in ix))/det
 base=K2+(P[0,0]*P[1,1]-P[0,1]**2)/det
 M=np.array([[ -D(d[b,3],a,b==0)+(1/r**2 if a==b==0 else 0)-z[a]*z[b]+sum(G[l,a,b]*z[l] for l in ix) for b in ix] for a in ix])+P*H
 Y=np.exp(-2*y[3])/r**2-dot(z,z)+H**2
 cod=np.array([d[0,9+a]-d[1,8+a]+sum(-G[l,0,a]*P[1,l]+G[l,1,a]*P[0,l] for l in ix) for a in ix])
 ang=np.array([d[a,11]+H*z[a]-dot(P[a],z) for a in ix])
 C2=2*dot(cod,cod)/det+4*dot(ang,ang)
 space=4*base**2+8*norm(M)+4*Y**2
 x,b,p,a=y[4:8];X=x*x+b*b
 V=X*(9+X*(8*X-16.5))+.5*b*b+(1+.25*X)*p*p+(1.5+.25*X)*a*a-2
 W=2*k/3*V;T=(y[12:]**2).sum(axis=0)
 Rij=k*(d[:,None,4:8]*d[None,:,4:8]).sum(axis=2)+W*g
 j=k*(d[:,4:8]*y[None,12:]).sum(axis=1)
 Rnn=k*T-W
 R=tr(Rij)+2*W-Rnn
 Ric2=norm(Rij)+2*W**2+Rnn**2-2*dot(j,j)
 E=base*g+2*M-Rij;Ea=tr(M)+Y-W
 K=space-4*C2+4*(norm(E)+2*Ea**2)
 C=K-4/3*Ric2+R*R/6
 ham=tr(E)+2*Ea-Rnn
 mom=np.array([-sum(inv[a,1]*cod[a] for a in ix),sum(inv[a,0]*cod[a] for a in ix)])-2*ang-j
 mom2=np.sqrt(np.maximum(0,dot(mom,mom)))
 norm0=1+abs(base)+abs(Y)+abs(tr(M))+abs(Rnn)+abs(tr(Rij))+abs(W)
 sel=r[:,0]<1.4
 mx=lambda a:np.max(abs(a[sel]))
 global violations;violations=np.array([abs(ham/norm0),abs(mom2/norm0)])
 global maps;maps=(C,K,E,Ea,T,V,Rnn)
 return [mx(ham/norm0),mx(mom2/norm0),mx(C),mx(K),mx(R),mx(Ric2),C[0,0],K[0,0],R[0,0],np.sqrt(y[2,0]).mean()*h*y.shape[2]/L,np.min(det[sel]),mx(H),np.min(np.hypot(x,b)[sel])]
