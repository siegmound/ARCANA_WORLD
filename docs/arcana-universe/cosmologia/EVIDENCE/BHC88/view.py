import numpy as np
from scipy.integrate import cumulative_simpson
def load(name,sub=3):
 d=np.load('flow_'+name+'_32_'+str(sub)+'_0.42.npz');x=d['labels'];a=d['frames'];return x,a
def sel(x):
 return (x<.84).all(1)&(np.linalg.norm(x,axis=1)>.95)
if __name__=='__main__':
 x,a=load('n256_0_8')
 F=cumulative_simpson(a[:,:,5],x=a[:,:,2],axis=0,initial=0)
 s=(a[19,:,5]<0)&(x<.84).all(1)
 for i in [19,22,24,25,26,27,28]:
  b=a[i,s];print(i,len(b),np.linalg.norm(b[:,:2],axis=1).min(),(b[:,5]<0).sum(),F[i,s].min(),b[:,5].min(),b[:,5].max(),b[:,4].min(),b[:,4].max())
