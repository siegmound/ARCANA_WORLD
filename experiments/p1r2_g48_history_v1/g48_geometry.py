"""Exact algebraic cubed-sphere geometry and parametric hanging-node constraints."""
import itertools
import numpy as np
from scipy.linalg import block_diag
AXES=np.eye(3)
def frame(patch):
 i=patch//2;n=AXES[i]*(1 if patch%2==0 else -1);a=AXES[(i+1)%3];b=np.cross(n,a);return a,b,n
def mapping(patch,z,bounds):
 z=np.asarray(z);lo=np.array(bounds)[:,0];hi=np.array(bounds)[:,1];h=(hi-lo)/2;v=(hi+lo)/2+z*h;a,b,n=frame(patch);xi,eta,s=v.T;d=np.sqrt(1+xi*xi+eta*eta);direction=n+xi[:,None]*a+eta[:,None]*b;r=1+s;X=direction*r[:,None]/d[:,None]
 J=np.empty((len(z),3,3));J[:,:,0]=r[:,None]*(a/d[:,None]-direction*xi[:,None]/d[:,None]**3)*h[0];J[:,:,1]=r[:,None]*(b/d[:,None]-direction*eta[:,None]/d[:,None]**3)*h[1];J[:,:,2]=direction/d[:,None]*h[2]
 return X,J
class Cell:
 def __init__(self,patch,bounds=None,level=0):self.patch=patch;self.bounds=np.array(bounds if bounds is not None else [[-1,1],[-1,1],[0,1]],float);self.level=level
 def children(self):
  mid=self.bounds.mean(axis=1)
  return [Cell(self.patch,[[self.bounds[j,0],mid[j]] if bit[j]==0 else [mid[j],self.bounds[j,1]] for j in range(3)],self.level+1) for bit in itertools.product([0,1],repeat=3)]
 def inverse(self,X):
  a,b,n=frame(self.patch);dn=X@n
  if dn<=0:return None
  root=np.array([X@a/dn,X@b/dn,np.linalg.norm(X)-1]);lo=self.bounds[:,0];hi=self.bounds[:,1];u=2*(root-lo)/(hi-lo)-1
  if np.max(abs(u))>1+1e-10:return None
  return u
 def map(self,z):return mapping(self.patch,z,self.bounds)
def mesh(n):
 cells=[Cell(i) for i in range(6)]
 if n>=13:cells=cells[1:]+cells[0].children()
 if n>=20:
  target=next(c for c in cells if c.patch==0);cells.remove(target);cells+=target.children()
 assert len(cells)==n;return cells
def basis(z,degree):
 z=np.asarray(z);values=[];ders=[]
 for j in range(3):
  t=z[:,j]
  if degree==2:values.append(np.array([t*(t-1)/2,1-t*t,t*(t+1)/2]).T);ders.append(np.array([t-.5,-2*t,t+.5]).T)
  else:values.append(np.array([(1-t)/2,(1+t)/2]).T);ders.append(np.tile([-.5,.5],(len(z),1)))
 indices=list(itertools.product(range(degree+1),repeat=3));N=np.empty((len(z),len(indices)));grad=np.empty((len(z),len(indices),3))
 for i,index in enumerate(indices):
  N[:,i]=np.prod([values[j][:,index[j]] for j in range(3)],axis=0)
  for a in range(3):grad[:,i,a]=np.prod([ders[j][:,index[j]] if j==a else values[j][:,index[j]] for j in range(3)],axis=0)
 return N,grad
def constraints(cells,degree):
 local=list(itertools.product(np.linspace(-1,1,degree+1),repeat=3));points=[];lookup={};maps=[]
 for cell in cells:
  X,_=cell.map(local);ids=[]
  for x in X:
   key=tuple(np.round(x,12))
   if key not in lookup:lookup[key]=len(points);points.append(x)
   ids.append(lookup[key])
  maps.append(np.array(ids))
 relations={}
 for i,x in enumerate(points):
  candidates=[]
  for k,c in enumerate(cells):
   u=c.inverse(x)
   if u is None or np.min(abs(abs(u)-1))>1e-9:continue
   if np.all(np.min(abs(u[:,None]-np.linspace(-1,1,degree+1)[None,:]),axis=1)<1e-9):continue
   candidates.append((np.prod(c.bounds[:,1]-c.bounds[:,0]),k,u))
  if candidates:
   _,k,u=max(candidates,key=lambda t:t[0]);N,_=basis(u[None,:],degree);relations[i]={int(j):float(v) for j,v in zip(maps[k],N[0]) if abs(v)>1e-13}
 independent=[i for i in range(len(points)) if i not in relations];free={v:k for k,v in enumerate(independent)};cache={}
 def resolve(i,trail=()):
  if i in cache:return cache[i]
  if i in trail:raise ValueError('HANGING_CYCLE')
  row=np.zeros(len(free))
  if i in free:row[free[i]]=1
  else:
   for j,w in relations[i].items():row+=w*resolve(j,trail+(i,))
  cache[i]=row;return row
 C=np.array([resolve(i) for i in range(len(points))]);assert np.max(abs(C.sum(axis=1)-1))<1e-10
 return C,maps,np.array(points),relations
