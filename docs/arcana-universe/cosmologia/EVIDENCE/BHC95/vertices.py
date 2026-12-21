from analyze import *
def vertices(z):
 f=CubicSpline(z.t,z[['lapse','Tx','Tu']])
 def rhs(t,w):
  alpha,X,U=f(t);a,b,v,u,tau=w
  return alpha*np.array([v,u,-X*a,-U*b,1])
 def peak(t,w):
  a,b,v,u,_=w
  return 3*v*b+a*u if t>start+1e-10 else 1.
 peak.direction=-1
 for start in [0,.10,.20,.30,.40,.50,.55,.60]:
  # launch at specified central proper time using an integral of the lapse
  t0=brentq(lambda t:f.integrate(0,t)[0]-start,0,z.t.max())
  startTau=start;start=t0
  sol=solve_ivp(rhs,[t0,z.t.max()],[0,0,1,1,startTau],events=peak,method='DOP853',rtol=1e-11,atol=1e-13,max_step=.005)
  a,b,v,u,tau=sol.y[:,-1]
  assert sol.success and min(sol.y[0,1:])>0 and min(sol.y[1,1:])>0
  yield [z.run.iloc[0],startTau,tau,sol.y_events[0][0,-1] if len(sol.t_events[0]) else np.nan,a**3*b,a*a*(3*v*b+a*u)]
if __name__=='__main__':
 a=pd.read_csv('tracks.csv')
 rows=[]
 for n in ('ref320','ref256','alt256','patch192_20','patch192_26','patch256_20','patch256_26'):
  rows.extend(vertices(a[(a.run==n)&(a.domain=='inner')]))
 pd.DataFrame(rows,columns=['run','startTau','endTau','turnTau','Vfinal','dVfinal']).to_csv('vertices.csv',index=False)
