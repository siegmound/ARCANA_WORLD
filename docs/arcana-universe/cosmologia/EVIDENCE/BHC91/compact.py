from wall import *
from scipy.linalg import eigh
def background(n):
 sol=bg.solve(8,-2,1.,2e-9);assert sol.success
 L=4*np.exp(sol.p[0]);h=sol.p[1]
 x,y,v,w,A,B=bg.profile(sol,n)
 return L,h,x,y,v,w,A,B
def static(n):
 L,h,x,y,v,w,A,B=background(n)
 dz=L/n;z=np.arange(n)*dz;X=x*x+y*y
 en=.5*(v*v+w*w)+fields(x,y,8)[0]-.5
 implied=-bg.k/3*np.sum(v*v+w*w)/np.exp(-2*A).sum()
 M=np.diag(np.exp(2*A))
 diff=np.roll(np.eye(n),-1,axis=0)-np.eye(n)
 D=diff.T@(np.exp(2*(A+np.roll(A,-1)))[:,None]*diff)/dz**2
 vals=[]
 for mass in (2,3):
  lam,V=eigh(D+np.diag(np.exp(4*A)*(mass+.5*X)),M,subset_by_index=[0,2])
  p=V[:,0]**2*np.exp(2*A)
  vals.extend([lam[0],lam[1]-lam[0],1/(n*np.sum(p*p)),p.max()/p.min()])
 t=np.arange(n//4+1)*dz
 from scipy.interpolate import CubicSpline
 g=CubicSpline(t,en[:len(t)])
 widths=[2*(L/4-brentq(lambda z:g(z)-threshold,0,L/4)) for threshold in (.5*en.max(),.5*(en.max()+en.min()))]
 if n==512:np.savetxt('circle.csv',np.c_[z,x,y,X,en,A,n*p],delimiter=',',header='chi,x,y,X,energy,A,relprobA',comments='')
 return [n,L,h,implied,h*np.exp(-2*A[n//4]),en.min(),en.max(),sum(en)*dz/2,sum(np.exp(4*A)*en)*dz/2,*widths,*vals]
if __name__=='__main__':
 with open('circle_checks.csv','w') as f:
  wr=csv.writer(f);wr.writerow('N L h sumrule hwall Emin Emax halfEnergy weighted width contrastWidth phi2 gapPhi partPhi ratioPhi a2 gapA partA ratioA'.split())
  for n in [128,256,512,1024]:
   row=static(n);print(row);wr.writerow(row)
