from wall import *
def spectra():
 with open('walls.csv','w') as f,open('bound.csv','w') as l:
  a=csv.writer(f);b=csv.writer(l)
  a.writerow('branch L h x0 y0 slope tension width stress peak m0 m1 m2 m3 m4 phi0 phi1'.split())
  b.writerow('branch L h phi0 phi1 a0 tailLength participation inWidth'.split())
  for name,amp in [('broad',1),('narrow',.75)]:
   for L in [10,16]:
    sol=kink(L,amp);assert sol.success;pp=props(sol,L)
    for h in [.08,.04,.02,.01]:
     a.writerow([name,L,h,*pp,*modes(sol,L,h)])
   x=np.linspace(-10,10,2001);q,y,r,s=profile(sol,x)
   rho=.5*(r*r+s*s)+fields(q,y,8)[0]-.5
   np.savetxt(name+'.csv',np.c_[x,q,y,rho,2+.5*(q*q+y*y)],delimiter=',',comments='',header='z,x,y,rho,mass2')
   for L in (32,80,160,240):
    for h in (.04,.02):
     t=np.linspace(-L,L,round(2*L/h)+1)[1:-1]
     q,y,*_=profile(sol,np.clip(t,-16,16));X=q*q+y*y
     lam,Q=eigh_tridiagonal(2/h**2+2+.5*X,np.full(len(t)-1,-1/h**2),select='i',select_range=(0,1))
     p=Q[:,0]**2
     b.writerow([name,L,h,*lam,lam[0]+1,1/np.sqrt(2.5-lam[0]) if lam[0]<2.5 else '',h/np.sum(p*p),sum(p[abs(t)<pp[4]/2])])
if __name__=='__main__':spectra()
