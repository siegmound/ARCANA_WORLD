from surfaces import *
from scipy.linalg import eigh
def probe(name):
 n=int(name[1:].split('_')[0])
 frames=states(name);h,r,u,J,B=grid(n,.2);R=r[:frames.shape[1],0]
 with open(root/('modes_'+name+'.csv'),'w') as stream:
  out=csv.writer(stream);out.writerow('t r length eig0 gap participation uniform residual'.split())
  for j in (0,10,14,16,18,19,22,25,28):
   for r0 in (.8,1.,1.2):
    v=CubicSpline(R,frames[j],axis=0)(r0)
    dl=h*B[0]*np.sqrt(v[:,5])
    edge=.5*(dl+np.roll(dl,-1));w=.5*(edge+np.roll(edge,1))
    X=v[:,7]**2+v[:,8]**2
    D=np.roll(np.eye(n),-1,axis=0)-np.eye(n)
    A=D.T@(D/edge[:,None])+np.diag(w*(3+.5*X))
    lam,basis=eigh(A,np.diag(w),subset_by_index=[0,1])
    y=basis[:,0]
    out.writerow([.05*j,r0,sum(w),lam[0],lam[1]-lam[0],1/(sum(w)*sum(w*y**4)),sum(w*y)**2/sum(w),np.linalg.norm(A@y-lam[0]*w*y)])
if __name__=='__main__':
 for name in ['n320_0_8','n256_0_8','n256_1_8']:probe(name)
