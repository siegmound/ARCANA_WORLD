"""Komabayashi–Fei 2010 baseline, pressure extension of its common Gibbs gauge."""
from env import CON,Executor,Task,Path,save
from iron import kf_ambient,derivative
import sys
from math import exp,expm1
from functools import lru_cache
import numpy as np
from scipy.optimize import brentq,minimize_scalar
from scipy.integrate import solve_ivp
from numpy.polynomial.legendre import leggauss

P0=1e5
T0=298.15
R=8.31446261815324
DEBYE=leggauss(24)
BM={
    "bcc":(7.09,164.,5.29,6.5),
    "fcc":(6.835,165.3,5.5,6.5),
    "liq":(6.921,124.,5.77,5.22),
}


def alpha0(phase,t):
    return (2.62+.0018*t)*1e-5 if phase=="bcc" else (6.4 if phase=="fcc" else 9.2)*1e-5


def alpha_integral(phase,t):
    if phase=="bcc":
        return 1e-5*(2.62*(t-T0)+.0009*(t*t-T0*T0))
    return alpha0(phase,t)*(t-T0)


def third_order_bm(x,k0,kp):
    y=x**(-2/3)
    return 1.5*k0*1e9*y**2.5*(y-1)*(1+.75*(kp-4)*(y-1))


def dew_thermal(x,t):
    k=1.875/(1.875-1.305)
    gamma=1.305+(1.875-1.305)*x**k
    theta=417*x**(-1.305)*exp((1.875-1.305)*(1-x**k)/k)
    z=theta/t
    window=.5*z*(DEBYE[0]+1)
    integ=.5*z*(DEBYE[1]@(window**3/np.expm1(window)))
    v=6.765e-6*x
    energy=9*R*t*integ/z**3
    extras=1.5*R*t*t*(1.87*3.7e-5*x**1.87+1.339*1.95e-4*x**1.339)
    return (gamma*energy+extras)/v


def dew_pressure(x,t):
    y=x**(1/3)
    cold=3*165e9*(1-y)/y**2*exp(1.5*(4.97-1)*(1-y))
    return cold+dew_thermal(x,t)-dew_thermal(x,T0)+P0


@lru_cache(maxsize=256)
def hcp_floor(t):
    fold=minimize_scalar(lambda x:dew_pressure(x,t),bounds=(.8,1.6),method="bounded",options={"xatol":1e-11})
    if not fold.success:
        raise ValueError("HCP_PRESSURE_FLOOR")
    return fold.x,fold.fun


def volume(phase,p,t):
    if not (P0<=p<=360e9 and T0<=t<=7000):
        raise ValueError("KF_PUBLISHED_DOMAIN")
    if phase=="hcp":
        ceiling,floor=hcp_floor(t)
        if p<=floor:
            raise ValueError("HCP_REFERENCE_PATH_BELOW_POSITIVE_KT_BRANCH")
        return 6.765e-6*brentq(lambda x:dew_pressure(x,t)-p,.35,ceiling,xtol=1e-13)
    v,k,kp,delta=BM[phase]
    root=brentq(lambda x:third_order_bm(x,k,kp)-(p-P0),.35,1.000000001,xtol=1e-13)
    # With eta=V/V(1bar,T), integration is autonomous in the known integral of alpha0.
    # Solve once per prescribed P/T state and preserve the exact ambient law.
    s=alpha_integral(phase,t)
    result=solve_ivp(lambda a,y:[expm1(delta/1.4*expm1(1.4*y[0]))],(0,s),[np.log(root)],
                     rtol=2e-10,atol=2e-12)
    if not result.success:
        raise ValueError("AG_INTEGRATION")
    return v*1e-6*exp(result.y[0,-1]+s)


def gibbs(phase,p,t,n=20):
    if phase=="hcp":
        volume(phase,P0,t)
    zs,ws=leggauss(n)
    scale=.5*(p-P0)
    v=np.array([volume(phase,P0+scale*(z+1),t) for z in zs])
    return kf_ambient(phase,t)+scale*(ws@v)


def compare_state(inp):
    phase,p,t=inp
    v=volume(phase,p,t)
    dVdT=derivative(lambda x:volume(phase,p,x),t,.4)
    dVdP=derivative(lambda x:volume(phase,x,t),p,1e7)
    kt=-v/dVdP
    try:
        g=gibbs(phase,p,t)
        s=-derivative(lambda x:gibbs(phase,p,x),t,.4)
    except ValueError as exc:
        return dict(phase=phase,pressure_Pa=p,T=t,V=v,KT=kt,alpha=dVdT/v,
                    Gibbs_admitted=False,error=str(exc),hcp_floor_Pa=hcp_floor(t)[1])
    v_num=derivative(lambda x:gibbs(phase,x,t),p,1e7)
    deltaS_over_P=( -derivative(lambda x:gibbs(phase,p+1e7,x),t,.4)
                   +derivative(lambda x:gibbs(phase,p-1e7,x),t,.4))/(2e7)
    h=g+t*s
    def h_at(x):
        gx=gibbs(phase,p,x)
        return gx-x*derivative(lambda y:gibbs(phase,p,y),x,.4)
    cp=(h_at(t+2)-h_at(t-2))/4
    return dict(phase=phase,pressure_Pa=p,T=t,G=g,V=v,H=h,S=s,alpha=dVdT/v,KT=kt,Cp=cp,
                refinement_G_error_J_mol=abs(g-gibbs(phase,p,t,32)),
                V_relative_error=abs(v_num/v-1),
                Maxwell_relative=abs(deltaS_over_P+dVdT)/max(abs(dVdT),1e-16),
                regime="low-pressure bcc extrapolated diagnostic" if phase=="bcc" and p>5e9 else
                       "published high-pressure model range; direct experiment coverage narrower")


def run(dest):
    phases=("bcc","fcc","hcp","liq")
    inputs=[(k,p*1e9,t) for k in phases for p in CON["iron"]["KF_pressure_GPa"] for t in (2800.,4900.,6000.)]
    with Executor(compare_state,8,len(inputs),seconds=100) as ex:
        states=[r for _,r in ex.map(Task(("KF",*k),k) for k in inputs)]
    crossings=[]
    for p,reference in CON["iron"]["KF_transition_controls"]:
        P=p*1e9
        def diff(t):
            return gibbs("liq",P,t)-gibbs("hcp",P,t)
        try:
            t=brentq(diff,reference-600,reference+600,xtol=1e-7)
            hs,ls=[compare_state((name,P,t)) for name in ("hcp","liq")]
            slope=(ls["V"]-hs["V"])/(ls["S"]-hs["S"])*1e9
            delta=gibbs("fcc",P,t)-gibbs("hcp",P,t)
            crossings.append(dict(P_GPa=p,expected_K=reference,pair_T=t,
                abs_error_K=abs(t-reference),fcc_minus_hcp_J_mol=delta,Clapeyron_K_GPa=slope,
                hcp=hs,liq=ls,
                pair_control=abs(t-reference)<=100 and ls["S"]>hs["S"]))
        except ValueError as exc:
            crossings.append(dict(P_GPa=p,expected_K=reference,error=str(exc),pair_control=False))
    floors=[{"T_K":t,"pressure_floor_GPa":hcp_floor(t)[1]/1e9} for t in (2500,2800,4900,6000)]
    cutoff=brentq(lambda t:hcp_floor(t)[1]-P0,2000,2800)
    save(dest,dict(states=states,crossings=crossings,hcp_pressure_floors=floors,
                   hcp_reference_path_max_K=cutoff,published_pair_controls_pass=all(r["pair_control"] for r in crossings),
                   hypothetical_high_pressure_bcc_modeled=False,energy_offsets_added=False,qualified_alloy=False))


if __name__=="__main__":
    run(Path(sys.argv[1]))
