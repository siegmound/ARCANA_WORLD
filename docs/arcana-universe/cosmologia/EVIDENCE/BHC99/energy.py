from horizon import *
os.chdir(project97)
def sample():
 for rr in (1.3,1.8,2.,2.4,2.8,3.):
  H,S,x,y,p,*_=data(np.array([[rr]]),np.array([[0.]]),8)
  X=x*x+y*y
  pot=X*(9+X*(8*X-16.5))+.5*y*y-2
  grad=(warp(0,1)[1:]**2).sum()/H**2
  den=.5*(p*p+grad)+pot
  yield [rr,0.,*[float(v.item()) for v in (p*p,grad,pot,den,den+2)]]
if __name__=='__main__':
 pd.DataFrame(sample(),columns='r u pi2 grad2 V energy energyWithoutConstant'.split()).to_csv('initial_energy.csv',index=False)
