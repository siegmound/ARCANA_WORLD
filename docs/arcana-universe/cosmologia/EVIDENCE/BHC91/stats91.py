import numpy as np
def read(n):return np.genfromtxt(n+'.csv',names=True,delimiter=',',dtype=None,encoding='utf8')
if __name__=='__main__':
 a=read('pulse')
 for name in ['broad','narrow']:
  for eps in [-.05,0,.05]:
   b=a[(a['branch']==name)&(a['h']==.01)&(a['perturb']==eps)]
   print(name,eps,max(b['maxShift']),min(b['minRad']),max(abs(b['energy']/b['energy'][0]-1)))
 a=read('n320_0_8_wall');b=read('n256_0_8_wall');print(a['theta'][11:].min(),a['theta'][11:].max(),abs(a['theta']-b['theta']).max(),a['theta'][-11:].min(),a['theta'][-11:].max())
