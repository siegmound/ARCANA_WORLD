"""Komabayashi 2014 tables 1–3, separate from KF2010 and all Fe-Ni references."""
from r6env import Path,save
from math import exp,expm1,log
from functools import lru_cache
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
from numpy.polynomial.legendre import leggauss
import numpy as np
import sys

R=8.314462618
P0=1e5
T0=298.15
# V0 cm^3/mol, K0 GPa, K0', alpha0 1e-5/K, delta0, kappa; phases per source.
VT={"fcc":(6.82,163.4,5.38,7,5.5,1.4),"hcp":(6.753,163.4,5.38,5.8,5.1,1.4),
    "Fe_liq":(6.88,148,5.8,9,5.1,.56),"B1":(12.256,149,3.83,4.5,4.25,1.4),
    "FeO_liq":(13.16,128,3.85,4.7,4.5,1.4)}
GT={"fcc":(16300.921,381.47162,-52.2754,.000177578,-395355.43,-2476.28),
    "hcp":(12460.921,386.99162,-52.2754,.000177578,-395355.43,-2476.28),
    "Fe_liq":(-9007.3402,290.29866,-46,0,0,0),
    "B1":(-279318,252.848,-46.12826,-.0057402984,0,0),
    "FeO_liq":(-245310,231.879,-46.12826,-.0057402984,0,0)}


@lru_cache(maxsize=8192)
def volume(phase,P,T,variant):
    if not P0<=P<=330e9 or not 298<=T<=7000:
        raise ValueError("K2014_DIAGNOSTIC_DOMAIN")
    v,k,kp,alpha,delta,kappa=VT[phase]
    def cold(x):
        return 3*k*1e9*(1-x)/x**2*exp(1.5*(kp-1)*(1-x))
    x=brentq(lambda x:cold(x)-(P-P0),.5,1.00000001,xtol=1e-13)
    s=alpha*1e-5*(T-T0)
    if variant=="cold_ratio":
        return v*1e-6*x**3*exp(s*exp(delta/kappa*(x**(3*kappa)-1)))
    ambient_correction=1 if variant=="ambient_ratio" else 0
    eq=solve_ivp(lambda _a,y:[exp(delta/kappa*expm1(kappa*y[0]))-ambient_correction],
                 (0,s),[3*log(x)],rtol=1e-11,atol=1e-13)
    if not eq.success:
        raise ValueError("K2014_AG")
    return v*1e-6*exp(eq.y[0,-1]+ambient_correction*s)


@lru_cache(maxsize=2)
def rule(n):
    return leggauss(n)


def gibbs(phase,P,T,variant,n=24):
    a,b,c,d,e,f=GT[phase]
    g0=a+b*T+c*T*log(T)+d*T*T+e/T+f*T**.5
    z,w=rule(n)
    l=(P-P0)/2
    return g0+l*sum(weight*volume(phase,P0+l*(node+1),T,variant) for node,weight in zip(z,w))


def difference(fn,z,h):
    return (fn(z+h)-fn(z-h))/(2*h)


def mix(P,T,x,variant):
    v=x*volume("Fe_liq",P,T,variant)+(1-x)*volume("FeO_liq",P,T,variant)
    def vfunc(p,t):
        return x*volume("Fe_liq",p,t,variant)+(1-x)*volume("FeO_liq",p,t,variant)
    vp=(v-vfunc(P-2e6,T))/2e6
    alpha=difference(lambda t:vfunc(P,t),T,.3)/v
    return np.array([v*1e6,-v/vp/1e9,alpha*1e5])


def variant_report(variant):
    comparison=[]
    known={(136,4000):[(1,[5.18,587.2,1.78]),(.9,[5.53,569.1,1.66]),(0,[8.63,488.1,1.02])],
           (330,5000):[(1,[4.21,1259,.86]),(.9,[4.45,1201.5,.83]),(0,[6.59,951.3,.61])]}
    for (p,t),cases in known.items():
        for x,want in cases:
            values=mix(p*1e9,t,x,variant)
            comparison.append(dict(P_GPa=p,T=t,X_Fe=x,calculated=values.tolist(),published=want,
                                   max_relative=float(max(abs(values/want-1)))))
    P=330e9
    def fe(t,p=P):
        return gibbs("Fe_liq",p,t,variant)-gibbs("hcp",p,t,variant)
    pure={"reference_K":6380}
    try:
        t=brentq(fe,5500,6900)
        s=-difference(fe,t,.5)
        dV=volume("Fe_liq",P,t,variant)-volume("hcp",P,t,variant)
        finite=(t-brentq(lambda t:fe(t,P-.25e9),5500,6900))/.25
        pure.update(melting_K=t,clapeyron=dV/s*1e9,finite=finite,
                    fcc_minus_hcp=gibbs("fcc",P,t,variant)-gibbs("hcp",P,t,variant),latent_J_mol=t*s)
    except ValueError as exc:
        pure.update(error=str(exc),delta_G_at_6380=fe(6380))
    def activities(t):
        return tuple(exp((gibbs(s,P,t,variant)-gibbs(l,P,t,variant))/(R*t))
                     for s,l in (("hcp","Fe_liq"),("B1","FeO_liq")))
    binary={"reference_K":4330,"status":"PUBLISHED_IDEAL_DIAGNOSTIC_B2_MISSING"}
    try:
        eut=brentq(lambda t:sum(activities(t))-1,3500,5200)
        binary.update(pair_temperature_K=eut,activities=activities(eut))
    except ValueError as exc:
        binary.update(error=str(exc),activities_at_4330=activities(4330))
    derived=[]
    for phase in VT:
        p=200e9
        temp=5000
        g=lambda x:gibbs(phase,p,x,variant)
        h=.8
        cp=-temp*(g(temp+h)-2*g(temp)+g(temp-h))/h**2
        v=gibbs(phase,p,temp,variant)
        d=abs(difference(lambda z:gibbs(phase,z,temp,variant),p,2e7)/volume(phase,p,temp,variant)-1)
        derived.append(dict(phase=phase,heat_capacity_J_mol_K=cp,
                            quadrature_delta_G=abs(v-gibbs(phase,p,temp,variant,40)),dGdP_error=d))
    return dict(comparison=comparison,derivatives=derived,pure_Fe=pure,ideal_Fe_FeO=binary)


if __name__=="__main__":
    results={}
    for variant in ("ambient_ratio","fixed_reference_ratio","cold_ratio"):
        try:
            results[variant]=variant_report(variant)
        except (ValueError,OverflowError) as e:
            results[variant]={"error":str(e),"admitted":False}
    save(Path(sys.argv[1]),dict(variants=results,
         nonideal_high_pressure="published 1840K at 330GPa inconsistent with high-P experiments",
         no_hot_FeNiO_provider=True))
