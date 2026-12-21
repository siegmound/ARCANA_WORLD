from diag import *
import csv
from scipy.optimize import root
from scipy.ndimage import spline_filter
def solver(file):
 state=np.load(file);y,r,h,D,d,g,inv,P,H,G,z,det=parts(state)
 def prep(v,odd):
  p=np.concatenate([v[:8][::-1]*(-1 if odd else 1),v],axis=0)
  return spline_filter(p,order=3,mode='grid-wrap')
 tensors=[prep(y[l],l in (1,9)) for l in [0,1,2,3,8,9,10,11]]+[prep(d[l,3],l==0) for l in range(2)]
 tensors+=[prep(G[l,i,j],(i+j+l)%2==0) for l in range(2) for i in range(2) for j in range(2)]
 def evals(c,n):
  t=(np.arange(n)+.5)*np.pi/(2*n)
  m=2*np.arange(len(c))
  cs=np.cos(m[:,None]*t)
  a=c@cs;da=-(m*c)@np.sin(m[:,None]*t);dd=-(m*m*c)@cs
  R=a*np.sin(t);u=a*np.cos(t)
  coords=np.array([R/h+7.5,u/h])
  vals=[map_coordinates(v,coords,order=3,mode='grid-wrap',prefilter=False) for v in tensors]
  g0,g1,g2,W,p0,p1,p2,HH,z0,z1=vals[:10];ga=np.reshape(vals[10:],(2,2,2,n))
  dr=np.sin(t)-da*np.cos(t)/a;du=np.cos(t)+da*np.sin(t)/a
  det=g0*g2-g1*g1;l=np.sqrt((g2*dr**2-2*g1*dr*du+g0*du**2)/det)
  nr=(g2*dr-g1*du)/(det*l);nu=(g0*du-g1*dr)/(det*l)
  T=(da*np.sin(t)+u,da*np.cos(t)-R)
  length=g0*T[0]**2+2*g1*T[0]*T[1]+g2*T[1]**2
  sec=sum(T[i]*T[j]*(dr*ga[0,i,j]+du*ga[1,i,j]) for i in range(2) for j in range(2))
  curv=(a+2*da**2/a-dd-sec)/(length*l)+2*((1/R+z0)*nr+z1*nu)
  vel=(p0*T[0]**2+2*p1*T[0]*T[1]+p2*T[1]**2)/length+2*HH
  return vel+curv,vel-curv,a,np.mean(4*np.pi**2*(R*np.exp(W))**2*np.sqrt(length))
 return evals
if __name__=='__main__':
 with open('mots.csv','w') as stream:
  w=csv.writer(stream);w.writerow('N t modes branch minR maxR area radiusEq residual inMax success'.split())
  for n in (256,384,512):
   for j in range(1,6):
    f=Path(f'n{n}_c8_f1_full{j}.npy')
    if not f.exists():continue
    ev=solver(f)
    for count in (8,16):
     for tag,start in [('inner',.30-.032*j),('outer',.68+.06*j)]:
      sol=root(lambda c:ev(c,count)[0],np.r_[start,np.zeros(count-1)],tol=1e-10)
      out,inn,a,area=ev(sol.x,401)
      w.writerow([n,j/10,count,tag,min(a),max(a),area,(area/(2*np.pi**2))**(1/3),max(abs(out)),max(inn),sol.success])
      if count==16:np.savetxt(f'shape{n}_{j}_{tag}.txt',sol.x)
