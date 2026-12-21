from coupled import folder,root
import os,sys
sys.path.insert(0,str(folder('88')))
import flow
from check import states,grid,period
import numpy as np,pandas as pd
from scipy.interpolate import RectBivariateSpline
from concurrent.futures import ProcessPoolExecutor
names=['n256_0_8','n256_1_8','n320_0_8']
def compute(name):
 os.chdir(folder('88'));n=int(name[1:4])
 data=states(name)[:29];h,r,u,*_=grid(n,.2);r=r[:data.shape[1],0];u=u[0]
 # full polar angle, including both halves of compact coordinate
 theta=np.linspace(0,np.pi,401)
 radius=np.array([.76,.80,.85,.9,.95,1.,1.05])[:,None]
 nr,nu=np.sin(theta),np.cos(theta);x,y=radius*nr,radius*nu
 idx=(u<1.17)|(u>period-1.17);uu=(u[idx]+period/2)%period-period/2;ind=np.argsort(uu)
 out=[]
 for j,s in enumerate(data):
  g=[]
  for l in range(6):
   f=s[:,idx,l][:,ind]
   f=np.vstack(((-1 if l in (1,4) else 1)*f[:5][::-1],f))
   g.append(RectBivariateSpline(np.r_[-r[:5][::-1],r],uu[ind],f,kx=5,ky=5).ev(x,y))
  T,b,c,G,k,L=g;det=G*L-k*k
  br=(L*b-k*c)/det;bu=(G*c-k*b)/det
  alpha=np.sqrt(-T+b*br+c*bu)
  shift=br*nr+bu*nu;light=alpha*np.sqrt((L*nr**2+G*nu**2-2*k*nu*nr)/det)
  for rad,o,i in zip(radius[:,0],light-shift,-light-shift):
   out.append([j*.05,rad,o.max(),o.min(),i.max(),i.min(),o[::2].max()])
 pd.DataFrame(out,columns='t radius maxOut minOut maxIn minIn halfOut'.split()).to_csv(root/(name+'_cones.csv'),index=False)
 # Inherited flow uses grid units for t, one grid time is 0.05
 flow.states=lambda _:data
 os.chdir(root)
 flow.trace(name,3,40,.48)
if __name__=='__main__':
 with ProcessPoolExecutor(3) as pool:list(pool.map(compute,names))
