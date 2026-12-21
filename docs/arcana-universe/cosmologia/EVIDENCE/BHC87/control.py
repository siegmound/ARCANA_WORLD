import flow
from flow import *
from tempfile import TemporaryDirectory
# separate synthetic metric with a genuine minimum, no Einstein solution assumed
def toy(n,e,c):
 q=np.zeros((n//2,n,22));q[:,:,0]=-1
 q[:,:,[3,5,6]]=1;q[:,:,[14,16,17]]=-1;q[:,:,18]=1
 return q
with TemporaryDirectory() as tmp:
 old=flow.parent;flow.parent=Path(tmp);flow.initial=toy
 name='g64_0_8_1'
 np.savetxt(flow.parent/(name+'.csv'),np.arange(20)*.05,header='t',comments='')
 for j in range(1,20):
  t=j*.05;v=toy(64,0,8);z=1-.5*t+.5*t*t
  v[:,:,[3,5,6]]=z*z;v[:,:,[14,16,17]]=2*z*(t-.5);v[:,:,7]=t
  np.save(flow.parent/f'{name}_{j:02}.npy',v)
 trace(name,3,12)
 file=Path('flow_g64_0_8_1_12_3.npz')
 f=np.load(file)['frames'];file.unlink()
 t=np.arange(20)*.05;z=1-.5*t+.5*t*t
 for i in [3,4]:
  assert np.max(abs(f[:,:,i]-z[:,None]**i))<1e-10
  assert (np.argmin(f[:,:,i],axis=0)==10).all()
 print('positive control OK')
