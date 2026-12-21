from diag95 import *
import diag95 as d95
import pandas as pd
prev=root.parent/('BHC94' if (root.parent/'BHC94').exists() else 'v94')
for n in (128,192,256,320):
 path=prev/f'g{n}_0'
 _,r,u,*_=grid(n,.6);r=r[:,0];d95.W0=weights(r[:4]**2,0)
 def load(file):
  return np.memmap(path/file,dtype=float,mode='r').reshape(-1,n//2,n,22)
 jets0=[jets(s,r,u[0]) for s in [load('input.bin')[0],*load('states.bin')]]
 np.savez_compressed('jets'+str(n)+'.npz',J=jets0)
