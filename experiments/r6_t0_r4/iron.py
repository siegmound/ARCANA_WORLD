"""Independent implementations of pure-Fe reference equations, segregated by source."""
from context import CON, Path, save
from dataclasses import dataclass
from hashlib import md5
from math import exp, expm1, log, log1p
import json
import sys
import numpy as np
from scipy.optimize import brentq

R=8.31451


@dataclass(frozen=True)
class Fe:
    U0:float
    V0_cm3:float
    K0_GPa:float
    Kp:float
    theta0:float
    gamma0:float
    beta:float
    elec_micro:float
    g:float
    moment:float=0.
    entropy_R:float=0.
    T0:float=298.15

    @property
    def V0(self):
        return self.V0_cm3*1e-6

    def theta(self,x):
        return self.theta0*exp(self.gamma0/self.beta*(1-x**self.beta))

    def cold(self,x):
        y=1-x**(1/3)
        a=1.5*(self.Kp-1)
        return 9*self.K0_GPa*1e9*self.V0/a**2*(1+(a*y-1)*exp(a*y))

    def F(self,x,t):
        theta=self.theta(x)
        thermal=3*R*(t*log(-expm1(-theta/t))-self.T0*log(-expm1(-theta/self.T0)))
        correction=-1.5*R*self.elec_micro*1e-6*x**self.g*(t*t-self.T0*self.T0)
        magnetic=magnetic_G(t,self.moment,.4,True)-magnetic_G(self.T0,self.moment,.4,True)
        return self.U0+self.cold(x)+thermal+correction+magnetic-self.entropy_R*R*(t-self.T0)

    def P(self,x,t):
        y=x**(1/3)
        cold=3*self.K0_GPa*1e9*(1-y)/y**2*exp(1.5*(self.Kp-1)*(1-y))
        th=self.theta(x)
        gamma=self.gamma0*x**self.beta
        v=x*self.V0
        thermal=3*R*th*gamma/v*(1/expm1(th/t)-1/expm1(th/self.T0))
        electronic=1.5*R*self.elec_micro*1e-6*self.g*x**self.g*(t*t-self.T0*self.T0)/v
        return cold+thermal+electronic

    def state(self,p,t):
        if not (0<=p<=350e9 and 298.15<=t<=6000):
            raise ValueError("PUBLISHED_DOMAIN")
        lo,hi=.38,1.15
        x=brentq(lambda x:self.P(x,t)-p,lo,hi,xtol=1e-14,rtol=1e-13)
        v=x*self.V0
        vstep=1e-5
        kt=-x*(self.P(x+vstep,t)-self.P(x-vstep,t))/(2*vstep)
        if not (kt>0):
            raise ValueError("NONPOSITIVE_KT")
        S=-derivative(lambda t:self.F(x,t),t,.1)
        gibbs=self.F(x,t)+p*v
        return dict(G=gibbs,S=S,H=gibbs+t*S,V=v,KT=kt,pressure_error_Pa=abs(self.P(x,t)-p))


def magnetic_G(t,moment,p,zero_at_T0):
    if moment==0:
        return 0.
    tau=t/1043
    d=518/1125+11692/15975*(1/p-1)
    if tau<=1:
        f=1-(79/(140*p*tau)+474/497*(1/p-1)*(tau**3/6+tau**9/135+tau**15/600))/d
    else:
        f=-(tau**-5/10+tau**-15/315+tau**-25/1500)/d
    return R*t*log1p(moment)*(f-int(zero_at_T0))


PHASES={
    "bcc":Fe(0.,7.092,164,5.50,303,1.736,1.125,198,1.,moment=2.22),
    "fcc":Fe(4470.,6.9285,146.2,4.67,222.5,2.203,.01,198,.5),
    "hcp":Fe(4500.,6.8175,148.,5.86,227,2.20,.01,126,-.83),
    "liq":Fe(-100204.,7.957,83.7,5.97,263,2.033,1.168,198,.884,entropy_R=2.12,T0=1811.),
}


def derivative(fn,x,step):
    return (fn(x-2*step)-8*fn(x-step)+8*fn(x+step)-fn(x+2*step))/(12*step)


def kf_ambient(phase,t):
    """Komabayashi–Fei Table 3 and magnetic correction, at 1 bar only."""
    data={"fcc":(16300.921,381.47162,-52.2754,.000177578,0.,-395355.43,-2476.28*t**.5),
          "hcp":(14405.9211,384.8716162,-52.2754,.000177578,0.,-395355.43,-2476.28*t**.5)}
    if phase=="bcc":
        data["bcc"]=(1400.,124.06,-23.5143,-.00439752,-5.8927e-8,77359.,0.) if t<1811 else (
            -25383.581,299.31255,-46.,0.,0.,0.,2.29603e31*t**-9)
    if phase=="liq":
        if not 1811<=t<=7000:
            raise ValueError("KF_LIQUID_TABLE_DOMAIN")
        data["liq"]=(-9007.3402,290.29866,-46.,0.,0.,0.,0.)
    if not 298.15<=t<=7000:
        raise ValueError("KF_TABLE_DOMAIN")
    a,b,c,d,e,f,ext=data[phase]
    return a+b*t+c*t*log(t)+d*t*t+e*t**3+f/t+ext+magnetic_G(t,2.22 if phase=="bcc" else 0.,.4,False)


def workbook_comparison(root):
    import xlrd
    reference=json.loads((root/"PMC.json").read_text())
    expected={u.split("/")[-1].split("?")[0]:u.split("md5=")[-1] for u in reference["media_urls"]}
    results=[]
    for number,(name,phase) in enumerate(PHASES.items(),2):
        basename=f"srep41863-s{number}.xls"
        path=root/basename
        checksum=md5(path.read_bytes()).hexdigest()
        if checksum!=expected[basename]:
            raise ValueError("WORKBOOK_PMC_MD5")
        book=xlrd.open_workbook(path)
        for sheet in book.sheets()[:2]:
            pressure_mode=sheet.name=="PRESSURE calculation"
            for i in range(16,sheet.nrows):
                r=sheet.row_values(i)
                if not isinstance(r[0],float) or not isinstance(r[16 if not pressure_mode else 17],float):
                    continue
                t=r[0]
                if t<phase.T0 or t>6000:
                    continue
                j=1 if pressure_mode else 0
                x=r[5+j]
                p=r[16+j]*1e5
                if not isinstance(x,float) or not 0<=p<=350e9:
                    continue
                g=phase.F(x,t)+p*x*phase.V0
                results.append(dict(phase=name,book=basename,sheet=sheet.name,excel_row=i+1,T_K=t,P_Pa=p,
                                    G_reference=r[11+j],G_reproduced=g,G_error_J_mol=g-r[11+j],
                                    pressure_error_Pa=phase.P(x,t)-p))
    if not results:
        raise ValueError("EMPTY_BOOK_REFERENCE")
    return results


def run(root):
    comparisons=workbook_comparison(root)
    crossings=[]
    for p,tref in CON["iron"]["reported_controls"]:
        P=p*1e9
        def contrast(t):
            return PHASES["liq"].state(P,t)["G"]-PHASES["hcp"].state(P,t)["G"]
        t=brentq(contrast,max(3500,tref-200),min(6000,tref+200),xtol=1e-8)
        states={k:phase.state(P,t) for k,phase in PHASES.items()}
        solid,liq=states["hcp"],states["liq"]
        ds=liq["S"]-solid["S"]
        dv=liq["V"]-solid["V"]
        stable=min(states,key=lambda k:states[k]["G"])
        slope=dv/ds*1e9
        trials=[]
        for h in [-.1,.1]:
            trials.append(brentq(lambda t:PHASES["liq"].state((p+h)*1e9,t)["G"]-
                PHASES["hcp"].state((p+h)*1e9,t)["G"],t-10,t+10))
        finite=(trials[1]-trials[0])/.2
        rows={}
        for k,phase in PHASES.items():
            ref=states[k]
            dp=derivative(lambda z:phase.state(z,t)["G"],P,1e6)
            dt=derivative(lambda z:phase.state(P,z)["G"],t,.2)
            rows[k]={"V_relative_error":abs(dp/ref["V"]-1),"S_relative_error":abs(-dt/ref["S"]-1)}
        crossings.append(dict(P_GPa=p,reference_T=tref,melting_T=t,temperature_error_K=t-tref,
            phases=states,stable=stable,delta_S=ds,delta_V=dv,latent_J_mol=t*ds,
            Clapeyron_K_GPa=slope,finite_K_GPa=finite,derivative_checks=rows,
            equality_error_J_mol=abs(contrast(t)),
            passed=(abs(t-tref)<=50 and ds>0 and abs(slope/finite-1)<=.02 and stable in ("liq","hcp")
                    and max(max(r.values()) for r in rows.values())<=.02)))
    grid=[]
    for p in CON["iron"]["pressure_GPa"]:
        for t in (3500,4000,4500,5000,5500,6000):
            state={k:phase.state(p*1e9,t) for k,phase in PHASES.items()}
            grid.append(dict(P_GPa=p,T_K=t,phases=state,minimum=min(state,key=lambda k:state[k]["G"])))
    ambient=[dict(T_K=t,G={p:kf_ambient(p,t) for p in PHASES}) for t in (1811,1900,2500,3500,6000,7000)]
    save(root/"iron.json",dict(workbook=comparisons,crossings=crossings,common_gibbs_grid=grid,
         kf_ambient_slice=ambient,qualified=all(x["passed"] for x in crossings) and
          max(abs(x["G_error_J_mol"]) for x in comparisons)<=50,
         alloy_qualified=False,partition_qualified=False))


if __name__=="__main__":
    run(Path(sys.argv[1]))
