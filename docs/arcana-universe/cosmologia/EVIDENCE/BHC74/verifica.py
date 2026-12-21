"""Python 3. Unità L=1, kappa5^2=1. Eseguire senza dipendenze esterne."""
from math import sqrt,isclose
import json
def test(mu,b):
    def f(r): return 1-mu*r*r/(r**4+mu)
    def fp(r): return 2*mu*r*(r**4-mu)/(r**4+mu)**2
    def V(r): return b*b*r*r-f(r)
    def rho(r): return 6*mu**2/(r**4+mu)**2
    def pt(r): return rho(r)*(-1+8*r**4/(3*(r**4+mu)))
    inner,outer=[sqrt((mu+s*sqrt(mu*mu-4*mu))/2) for s in (-1,1)]
    lo,hi=0.,inner
    for _ in range(90):
        mid=(lo+hi)/2
        if V(mid)>0: hi=mid
        else: lo=mid
    a=(lo+hi)/2
    acc=b*b*a-fp(a)/2
    checks=[0<a<inner<outer,abs(f(inner))<1e-12,abs(f(outer))<1e-12,
            abs(V(a))<1e-12,acc>0,abs(sqrt(f(a))-b*a)<1e-12,
            abs((acc+fp(a)/2)/sqrt(f(a))-b)<1e-12,abs(fp(inner))>1e-8]
    for i in range(101):
        r=0.1*100**(i/100)
        h=r*1e-5
        d=lambda g:(g(r+h)-g(r-h))/(2*h)
        eq=lambda x,y:isclose(x,y,abs_tol=1e-7,rel_tol=1e-6)
        checks.extend([eq(d(f),fp(r)),eq(3*(2*(1-f(r))-r*fp(r))/(2*r*r),rho(r)),
                       eq((r*r*d(fp)+4*r*fp(r)+2*(f(r)-1))/(2*r*r),pt(r)),
                       eq(-d(rho),3*(rho(r)+pt(r))/r),rho(r)+pt(r)>=0])
    if not all(checks): raise ValueError((mu,b,[i for i,x in enumerate(checks) if not x]))
    return dict(mu=mu,b=b,a_min=a,r_minus=inner,r_plus=outer,acceleration=acc,kappa_inner=abs(fp(inner))/2,checks=len(checks))
rows=[test(m,b) for m in [4.01,5,9,25,100] for b in [.05,.25,.5,1]]
print(json.dumps(dict(total=sum(x['checks'] for x in rows),cases=rows),indent=2))
