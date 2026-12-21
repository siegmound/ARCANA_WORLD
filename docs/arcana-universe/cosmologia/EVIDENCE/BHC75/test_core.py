"""ARCANA 75. Python 3, numpy, scipy. Run from any directory. Produces JSON on stdout."""
import numpy as np,json
from scipy.integrate import solve_ivp
def W(q):
    x,y,p,a=q
    s=x*x+y*y
    U=2*s-2.5*s*s+s**3+.5*y*y+p*p+1.5*a*a+.25*s*(p*p+a*a)
    g=4-10*s+6*s*s+.5*(p*p+a*a)
    return U,np.array([x*g,y*(g+1),p*(2+.5*s),a*(3+.5*s)])
q0=np.array([1.,0.,0.,0.])
h=1.e-5
M=np.column_stack([(W(q0+h*z)[1]-W(q0-h*z)[1])/(2*h) for z in np.eye(4)])
def check(ok):
    if not ok: raise ArithmeticError('failed check')
check(np.allclose(M,np.diag([4.,1.,2.5,3.5]),atol=1e-7,rtol=0))
def rhs(t,Y):
    q,v,N,H=Y[:4],Y[4:8],Y[8],Y[9]
    return np.r_[v,-4*H*v-W(q)[1],H,np.exp(-2*N)-4*v@v]
def run(d,T,tol):
    q=q0+d[:4]; v=d[4:]
    E0=W(q)[0]+.5*v@v
    check(.5-1e-14<=E0<14/27 and q[:2]@q[:2]>2/3)
    Y=np.r_[q,v,-.5*np.log(2*E0),0.]
    sol=solve_ivp(rhs,[0,T],Y,method='DOP853',rtol=tol,atol=tol*.01,t_eval=np.linspace(0,T,321))
    check(sol.success)
    Q=sol.y[:4].T; V=sol.y[4:8].T; N,H=sol.y[8:]
    E=np.array([W(q)[0] for q in Q])+.5*np.sum(V*V,axis=1)
    err=max(abs(H*H+np.exp(-2*N)-2*E))
    check(err<1e-7 and max(np.diff(E))<1e-9 and min(H[1:]*np.sign(T))>0 and min(np.sum(Q[:,:2]**2,axis=1))>2/3)
    if not d.any():check(max(abs(N-np.log(np.cosh(sol.t))))<1e-8)
    return [float(err),float(np.linalg.norm(Q[-1]-q0)),float(E0),float(N[-1])]
rng=np.random.default_rng(75)
data=[]
for eps in [0.,.001,.03,.075]:
    for j in range(1 if not eps else 16):
        d=rng.normal(size=8);d*=eps/np.linalg.norm(d)
        for t in [-8.,8.]:
            x=run(d,t,1e-10); y=run(d,t,1e-12)
            diff=max(abs(np.subtract(x[1:],y[1:])))
            check(diff<1e-7)
            data.append(dict(delta=d.tolist(),T=t,error=y[0],distance=y[1],E0=y[2],N=y[3],difference=float(diff)))
# Independent negative control: stationary thin wall with alpha=1, h_in=1
# F=-1+R^2+1/(4R^6); use m chosen by solving stationary equations.
R=np.sqrt(.75); m=2*R**3*np.sqrt(1-R**2)
F=lambda r:-1+r*r+m*m/(4*r**6)
curv=(F(R+h)-2*F(R)+F(R-h))/h**2
check(abs(F(R))<1e-12 and abs(F(R+h)-F(R-h))<1e-11 and abs(curv-16)<1e-4)
print(json.dumps(dict(summary=dict(branches=len(data),max_constraint=max(x['error'] for x in data),max_difference=max(x['difference'] for x in data),max_E=max(x['E0'] for x in data),max_distance_end=max(x['distance'] for x in data),mass2=np.diag(M).tolist(),wall_Fpp=float(curv)),data=data),indent=2))
