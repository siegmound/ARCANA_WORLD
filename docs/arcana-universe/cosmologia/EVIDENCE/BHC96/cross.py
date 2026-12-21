from shell import *
from scipy.integrate import simpson
def check(name):
 os.chdir(folder('88'));n=int(name[1:4]);data=states(name)[:29];h,r,u,*_=grid(n,.2);r=r[:data.shape[1],0];u=u[0]
 ang=np.linspace(0,np.pi,401);nr=np.sin(ang);nu=np.cos(ang)
 idx=(u<1.23)|(u>period-1.23);uu=(u[idx]+period/2)%period-period/2;ix=np.argsort(uu)
 def metric(s):
  out=[]
  for l in range(7):
   f=s[:,idx,l][:,ix];f=np.vstack([(-1 if l in (1,4) else 1)*f[:6][::-1],f])
   out.append(RectBivariateSpline(np.r_[-r[:6][::-1],r],uu[ix],f,kx=5,ky=5))
  return lambda x,y:np.array([q.ev(x,y) for q in out])
 def area(q,x,y):
  _,_,_,g,k,l,A=q(x,y)
  a=np.gradient(x,ang,edge_order=2);b=np.gradient(y,ang,edge_order=2)
  return 4*np.pi*simpson(x*x*A*np.sqrt(g*a*a+2*k*a*b+l*b*b),x=ang)
 out=[]
 for j in [5,12,20,26]:
  g=metric(data[j]);d=metric(data[j,:,:,11:])
  for z in [.76,.9,1.05]:
   x,y=z*nr,z*nu
   T,b,c,G,k,L,A=g(x,y);det=G*L-k*k;br=(L*b-k*c)/det;bu=(G*c-k*b)/det
   al=np.sqrt(-T+b*br+c*bu)
   norm=np.sqrt((L*nr*nr+G*nu*nu-2*k*nu*nr)/det)
   for sign in (-1,1):
    vr=-br+sign*al*(L*nr-k*nu)/det/norm;vu=-bu+sign*al*(G*nu-k*nr)/det/norm
    def varied(h):return area(lambda a,b:g(a,b)+h*d(a,b),x+h*vr,y+h*vu)
    rates=[(varied(h)-varied(-h))/(2*h*varied(0)) for h in (1e-4,5e-5)]
    out.append([j*.05,z,sign,*rates])
 pd.DataFrame(out,columns='t radius sign rate1 rate2'.split()).to_csv(root/(name+'_check.csv'),index=False)
if __name__=='__main__':check(names[-1])
