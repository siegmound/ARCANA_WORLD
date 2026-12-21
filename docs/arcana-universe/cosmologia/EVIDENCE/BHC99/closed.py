import numpy as np,pandas as pd
from scipy.integrate import solve_ivp
k=.01
def rhs(t,y):
 a,h,q,p=y
 return [a*h,1/a**2-k*p*p/3,p,-4*h*p-2*q]
def zero(t,y):return y[1]
def stop(t,y):return y[1]+.1
stop.terminal=True
rows=[]
for dt in (.01,.005):
 for q in (2,3,4,5):
  for p in (-1,0,1):
   for h in (-.01,-.001,-.0001):
    a=(k*(q*q-2+p*p/2)/6-h*h)**(-.5)
    s=solve_ivp(rhs,[0,10],[a,h,q,p],rtol=1.e-11,atol=1.e-13,max_step=dt,method='DOP853',events=[zero,stop])
    A,H,Q,P=s.y;err=max(abs(H**2+1/A**2-k*(Q**2-2+P**2/2)/6))
    z=s.t_events[0];b=s.y_events[0]
    assert s.success and err<1e-10
    rows.append([dt,q,p,h,a,s.t[-1],len(z),*(list(z[:2])+[np.nan]*2)[:2],np.log(b[1,0]/b[0,0]) if len(b)>=2 else np.nan,err])
d=pd.DataFrame(rows,columns='dt q p H A end roots bounce turn efolds error'.split())
d.to_csv('closed.csv',index=False)
print(d.groupby(['dt','roots']).size(),d.efolds.max(),d.error.max())
print(d[d.dt==.005].nlargest(2,'efolds'))
