from view import *
from scipy.interpolate import CubicSpline
from pathlib import Path
import csv
x,a=load('n320_0_8')
b=load('n256_0_8')[1];c=load('n256_1_8')[1]
f=load('n320_0_8',5)[1]
s=(x<.84).all(1)&(a[19,:,5]<0)
assert s.sum()==84
dist=lambda arr:np.hypot(arr[:,:,0],arr[:,:,1])
outer=(dist(a[:29]).min(0)>.75)&(dist(b[:29]).min(0)>.75)
def budget(A):
 q=A[:,:,2]
 G=A[:,:,14:][:,:,[0,1,1,2]].reshape(*q.shape,2,2)
 def D(val):return np.stack([CubicSpline(t,v)(t,1) for t,v in zip(q.T,val.swapaxes(0,1))],axis=1)
 U=.5*np.linalg.solve(G,D(G));h=D(np.log(A[:,:,10]))
 theta=np.trace(U,axis1=-2,axis2=-1)+2*h
 shear=np.trace(U@U,axis1=-2,axis2=-1)+2*h*h-theta**2/4
 def integ(v):return cumulative_simpson(v,x=q,axis=0,initial=0)
 kin=integ(A[:,:,12]);pot=integ(A[:,:,13]);S=integ(shear);Q=integ(theta**2/4)
 return np.stack([kin,pot,kin-pot,S,Q,theta,theta+kin-pot+S+Q],axis=-1)
for label,mask,j in [('original',s,25),('outer',outer,28)]:
 A=a[:j+1,mask];d=budget(A);last=d[-1]
 print(label,mask.sum(),'limits',A[-1,:,2].min(),A[-1,:,2].max(),'min distance',dist(A).min(),'neg final',(A[-1,:,5]<0).sum())
 print('budget min max median',np.round(np.array([last.min(0),last.max(0),np.median(last,axis=0)]),6))
 print('rates',np.diff(A[:,:,3:5],axis=0).max((0,1)),'rank',A[-1,:,8:10].min(0),'cone',A[-1,:,6].max(),'theta0',abs(d[0,:,5]).max())
 assert np.all(np.diff(A[:,:,3:5],axis=0)<0) and d[1:,:,2].min()>0 and np.all(A[:,:,11]>0)
 for t in (b,c,f):
  B=t[:j+1,mask];print('error',abs(A-B).max((0,1))[[3,4,5]],abs(d[-1,:,2]-budget(B)[-1,:,2]).max())
 print('medians at .95,last',np.median(A[[19,-1],:,4],axis=1),np.median(d[[19,-1],:,2],axis=1))
 np.savetxt(label+'.csv',np.c_[x[mask],A[-1,:,[2,3,4,5,8,9]].T,last],delimiter=',',comments='',header='r0,u0,tau,J3,J4,Ric,s2,s3,Kint,Vint,Fint,shearInt,theta2Int,theta,closure')
 np.savez_compressed(label+'.npz',history=A,budget=d,labels=x[mask])
with open('stops.csv','w') as stream:
 w=csv.writer(stream);w.writerow('run lastSaved globalValid zone60 zone75'.split())
 for p in sorted(Path('.').glob('n*.csv')):
  z=np.loadtxt(p,skiprows=1,delimiter=',')
  def last(k):
   ok=np.logical_and.accumulate((z[:,k:k+3].max(1)<.01))
   return z[ok,0][-1] if ok.any() else -1
  w.writerow([p.stem,z[-1,0],last(1),last(11),last(15)])
