import numpy as np,csv,glob
from pathlib import Path
from scipy.interpolate import PchipInterpolator
from scipy.integrate import cumulative_simpson
def data(tag):
 obj=np.load(next(Path('.').glob('flow_'+tag+'*.npz')))
 return obj['labels'],obj['frames']
x,a=data('g320_0.35_8_1_32');xx,b=data('g256_0.55_8_1_32')
core=np.linalg.norm(x,axis=1)<.51
assert np.array_equal(x,xx)
def rate(a,i):
 q=a[:,:,2];v=np.log(a[:,:,i])
 return (v[1:]-v[:-1])/(q[1:]-q[:-1])
def stats(x,a):
 core=np.linalg.norm(x,axis=1)<.51
 t=np.arange(len(a))*.05
 # conservative per-trajectory integrated focusing check: theta <= -int Ric
 q=a[:,:,2];ric=a[:,:,5]
 integ=np.stack([cumulative_simpson(s,x=r,initial=0) for r,s in zip(q.T,ric.T)],axis=1)
 return [len(x),int(core.sum()),t[-1],q[-1].min(),q[-1].max(),rate(a,3).max(),rate(a,4).max(),a[:,:,11].min(),*a[-1,core,4].take([a[-1,core,4].argmin(),a[-1,core,4].argmax()]),a[:,core,5].min(),(ric[-1]<0).sum(),integ[1:].min(),integ[-1].min(),a[:,:,6].max(),a[:,core,8].min(),a[-1,core,9].min()]
with open('summary.csv','w') as f:
 w=csv.writer(f);w.writerow('run labels core t tauMin tauMax maxRate3 maxRate4 minDet minCore4 maxCore4 minRicCore negRicFinal minIntRic minFinalIntRic maxLowerCone minRank2Core minFinalRank3Core'.split())
 for p in sorted(Path('.').glob('flow_*.npz')):
  d=np.load(p);s=stats(d['labels'],d['frames'])
  w.writerow([p.stem,*s]);print(p.stem,np.round(s[5:7]+s[11:14],6))
  assert s[5]<0 and s[6]<0 and s[7]>0 and s[12]>0
# equal proper time
times=np.arange(0,59)*.01
common=np.stack([PchipInterpolator(q[:,2],q[:,[3,4,5]])(times) for q in a.transpose(1,0,2)],axis=1)
assert np.all(np.diff(common[:,:,:2],axis=0)<0)
np.savetxt('equal_tau.csv',np.c_[times,common[:,:,:2].min(1),common[:,:,:2].max(1),common[:,core,:2].min(1),common[:,core,:2].max(1)],delimiter=',',header='tau,min3,min4,max3,max4,min3core,min4core,max3core,max4core',comments='')
print('common final',common[-1,core,:2].min(0),common[-1,core,:2].max(0))
for i in [3,4,5,8,9]:
 print(i,abs(a[:,:,i]-b[:,:,i]).max(),a[:,core,i].min(),a[-1,core,i].min())
# SVD thresholds screen for a direct non-null interface, not rank certificates
with open('rank.csv','w') as f:
 w=csv.writer(f);w.writerow('t count rank2 rank3 coneBothNegative coneBothPositive'.split())
 for j in range(len(a)):
  def robust(i):
   p=a[j,core,i];q=b[j,core,i]
   return sum(np.minimum(p,q)>np.maximum(1e-5,10*abs(p-q)))
  w.writerow([.05*j,core.sum(),robust(8),robust(9),sum(a[j,core,7]<0),sum(a[j,core,6]>0)])
# Integrated inequality for the initially normal timelike congruence
with open('focus.csv','w') as stream:
 w=csv.writer(stream);w.writerow(['r0','u0','tau','J3','J4','Ric','integratedRic','upperJ4','lowerCone','upperCone'])
 for point,steps in zip(x,a.transpose(1,0,2)):
  q=steps[:,2];ric=steps[:,5]
  F=cumulative_simpson(ric,x=q,initial=0)
  upper=np.exp(-cumulative_simpson(F,x=q,initial=0))
  last=steps[-1]
  assert last[4]<upper[-1]+1e-4
  w.writerow([*point,*last[2:6],F[-1],upper[-1],*last[6:8]])
