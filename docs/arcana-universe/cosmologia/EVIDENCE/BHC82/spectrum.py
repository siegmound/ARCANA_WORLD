from model import *
from scipy.linalg import eigh,null_space
def spec(sol,g,lam,n):
 x,y,v,w,A,B=profile(sol,n)
 U,X,Y,xx,xy,yy=fields(x,y,g);V=U+lam
 h=sol.p[1];L=4*np.exp(sol.p[0])
 freq=np.fft.fftfreq(n,1/n)*2*np.pi/L
 D=np.fft.ifft(1j*freq[:,None]*np.fft.fft(np.eye(n),axis=0),axis=0).real
 e=np.exp(4*A);a=np.exp(2*A)
 diag=np.diag;G=D.T@(e[:,None]*D)
 P=diag(e*(4*V+36*(.5*(v*v+w*w)-6/k*B*B)))-12/k*G
 Z=diag(-72/k*e*B)@D;P+=Z+Z.T
 def cross(v,X):return diag(e*2*X)+6*diag(e*v)@D
 M,N=cross(v,X),cross(w,Y)
 H=np.block([[P,M,N],[M.T,G+diag(e*xx),diag(e*xy)],[N.T,diag(e*xy),G+diag(e*yy)]])
 W=diag(np.r_[6/k*a,a,a])
 constraint=np.hstack((D+diag(2*B),k/3*diag(v),k/3*diag(w)))
 basis=null_space(constraint)
 b,T=eigh(basis.T@H@basis,basis.T@W@basis)
 modes=basis@T[:,:6]
 r=H@modes-(W@modes)*b[:6]
 res=np.linalg.norm(r,axis=0)/(1+np.linalg.norm(W@modes,axis=0)*(1+abs(b[:6])))
 # linearized normal-normal Einstein equation, including four-curvature
 s,q,t=np.split(modes,3)
 vec=lambda x:x[:,None]
 rr=12*vec(B)*(D@s+2*vec(B)*s)+vec(1/a)*s*(12*h+3*b[:6])-k*(vec(v)*(D@q)+vec(w)*(D@t)+2*vec(v*v+w*w)*s-vec(X)*q-vec(Y)*t)
 def eig(op):return eigh(op,diag(a),eigvals_only=True)[:5]
 return b[:6],res,np.max(abs(rr),axis=0),eig(G),eig(G+diag(e*(2+.5*(x*x+y*y)))),eig(G+diag(e*(3+.5*(x*x+y*y)))),modes
