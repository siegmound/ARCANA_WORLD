from scipy.interpolate import CubicSpline
import numpy as np
for label in ['original','outer']:
 d=np.load(label+'.npz');a=d['history'];q=a[:,:,2];s=d['budget']
 def D(val):return np.stack([CubicSpline(t,v)(t,1) for t,v in zip(q.T,val.swapaxes(0,1))],axis=1)
 G=a[:,:,14:].reshape(*q.shape,3)[:,:,[0,1,1,2]].reshape(*q.shape,2,2)
 L=np.linalg.inv(np.linalg.cholesky(G))
 vals=np.linalg.eigvalsh(.5*L@D(G)@L.swapaxes(-1,-2))
 ang=D(np.log(a[:,:,10]));r3=D(np.log(a[:,:,3]))
 print(label,'final',np.min(vals[-1],0),np.max(vals[-1],0),ang[-1].min(),ang[-1].max(),r3[-1].max(),'S/F',np.min(s[-1,:,3]/s[-1,:,2]),'shear share',np.median(s[-1,:,3]/(-s[-1,:,5])))
 print('counts', (a[:,:,5]<0).sum(1)[18:],(vals[-1,:,1]>0).sum(), 'always neg?',np.sum(a[:,:,5].min(0)<0))
 np.savetxt(label+'_principal.csv',np.c_[d['labels'],vals[-1],ang[-1],r3[-1]],comments='',delimiter=',',header='r0,u0,slow,fast,angular,H3')
