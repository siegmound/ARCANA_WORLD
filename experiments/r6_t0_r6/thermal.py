"""Candidate P2 constitutive functions and a static manufactured comparison."""
from r6env import HERE,Path,save
from dataclasses import dataclass
from math import exp,log
from scipy.optimize import brentq
from base import ROOT,sha
import numpy as np
import sys,json

NUCLIDES={"U238":(4.468e9,9.4946e-5),"U235":(.704e9,5.68402e-4),
          "Th232":(14e9,2.6368e-5),"K40":(1.248e9,2.8761e-5)}


def heat_w(isotope,stock_kg,elapsed_years):
    if stock_kg is None or elapsed_years is None:
        raise ValueError("RADIOGENIC_STOCK_OR_AGE_UNKNOWN")
    if stock_kg<0 or elapsed_years<0:
        raise ValueError("NEGATIVE_STOCK_OR_ELAPSED_TIME")
    half,rate=NUCLIDES[isotope]
    return stock_kg*rate*exp(-log(2)*elapsed_years/half)


@dataclass(frozen=True)
class Enthalpy:
    heat_solid:float
    heat_liquid:float
    melting:float
    latent:float

    def __post_init__(self):
        if min(self.heat_solid,self.heat_liquid,self.melting,self.latent)<=0:
            raise ValueError("ENTHALPY_DOMAIN")

    def inverse(self,h):
        solid=self.melting*self.heat_solid
        liquid=solid+self.latent
        if h<solid:
            return h/self.heat_solid,0.
        if h<=liquid:
            return self.melting,(h-solid)/self.latent
        return self.melting+(h-liquid)/self.heat_liquid,1.

    def evaluate(self,t,fraction):
        if t<self.melting:
            if fraction!=0:
                raise ValueError("SOLID_PHASE_MISMATCH")
            return self.heat_solid*t
        if t>self.melting and fraction!=1:
            raise ValueError("LIQUID_PHASE_MISMATCH")
        if not 0<=fraction<=1:
            raise ValueError("PHASE_FRACTION")
        return self.heat_solid*self.melting+self.latent*fraction+self.heat_liquid*(t-self.melting)


def creep_rate(stress,P,T,mechanisms,grain,water):
    if min(T,grain)<=0 or min(P,water)<0:
        raise ValueError("CREEP_DOMAIN")
    factor=sum(A*abs(stress)**n*grain**(-m)*water**r*exp(-(E+P*V)/(8.314462618*T))
               for A,n,m,r,E,V in mechanisms)
    return np.copysign(factor,stress)


def g43_transfer(rows,flux_tol=1e-10):
    stored=[]
    for r in rows:
        if r["mask"]!="SUPPORTED":
            stored.append({"id":r["id"],"mask":r["mask"],"outward_W":None})
            continue
        keys=("depth_m","surface_geocentric_radius_m","absolute_pressure_Pa","flux_W_m2","source_area_m2","target_area_m2")
        if any(r.get(k) is None for k in keys):
            raise ValueError("G43_UNBOUND_AUTHORITY")
        radius=r["surface_geocentric_radius_m"]-r["depth_m"]
        if min(radius,r["source_area_m2"],r["target_area_m2"])<=0 or r["absolute_pressure_Pa"]<0:
            raise ValueError("G43_GEOMETRY_OR_PRESSURE")
        power=r["flux_W_m2"]*r["source_area_m2"]
        flux=power/r["target_area_m2"]
        if abs(flux*r["target_area_m2"]-power)>flux_tol*max(abs(power),1):
            raise ValueError("G43_FLUX")
        stored.append(dict(id=r["id"],mask=r["mask"],geocentric_radius_m=radius,
                           absolute_pressure_Pa=r["absolute_pressure_Pa"],flux_W_m2=flux,outward_W=power))
    return stored


def conductive(T0,T1,layer_length,conductivity):
    if len(layer_length)!=len(conductivity) or not len(layer_length):
        raise ValueError("LAYER_LAYOUT")
    if min(*layer_length,*conductivity)<=0:
        raise ValueError("INVALID_THERMAL_LAYER")
    resistance=np.asarray(layer_length)/conductivity
    flux=(T0-T1)/sum(resistance)
    T=T0-flux*np.r_[0,np.cumsum(resistance)]
    q=-np.diff(T)/resistance
    return dict(interface_T_K=T.tolist(),flux_W_m2=flux,layer_flux_W_m2=q.tolist(),
                error_relative=float(max(abs(q-flux))/max(abs(flux),1.)))


def run(path):
    evidence=ROOT.parent/"R6_T0_P1R4_G48S3_20261129_NEW01"
    datum=evidence/"mantle/domain.json"
    if sha(datum)!=json.loads((evidence/"MANIFEST.json").read_text())["files"]["mantle/domain.json"]:
        raise ValueError("P2_ASSEMBLAGE_AUTHORITY")
    data=json.loads(datum.read_text())
    center=next(v for v in data["rows"] if v["input"]==["SLB_2011",40,1885,.15,11])
    response=data["response"]["40"][-1]
    cp=response["Cp"]/center["stock_mass_kg"]
    alpha=response["alpha"]
    rho=center["density"]
    s=np.linspace(0,1,9)
    pressure=40e9+s*1e9
    adiabat=1885*np.exp(alpha*(pressure-pressure[0])/(rho*cp))
    # Fixed-pressure planar test. Endpoint boundary layers are prescribed diagnostics.
    assembled=adiabat+20*(1-s)**8-20*s**8
    layers=json.loads((HERE/"thermal_layer_pin.json").read_text())
    lengths=[i["fraction"]*layers["length_m"] for i in layers["layers"]]
    thermal=conductive(assembled[0],assembled[-1],lengths,[i["k_W_m_K"] for i in layers["layers"]])
    stratified=np.interp(s,np.r_[0,np.cumsum(lengths)]/sum(lengths),thermal["interface_T_K"])
    enthalpy=Enthalpy(1200,1500,1900,320000)
    latent=[]
    for h in (2e6,2.28e6,2.36e6,2.6e6,3e6):
        t,f=enthalpy.inverse(h)
        latent.append(dict(h=h,T=t,phase_fraction=f,error=enthalpy.evaluate(t,f)-h))
    laws={"Newtonian_control":[(.5e-20,1,0,0,0,0)],
          "composite_fixture":[(4e-9,1,1,0,110000,2e-6),(2e-21,3,0,.2,170000,3e-6)]}
    mechanics={}
    for name,model in laws.items():
        t,p,grain,wet=1640,3e9,1e-3,1.
        rate=creep_rate(20e6,p,t,model,grain,wet)
        inverted=brentq(lambda x:creep_rate(x,p,t,model,grain,wet)-rate,0,1e9)
        mechanics[name]={"strain_rate":rate,"stress_relative":abs(inverted/20e6-1),
                         "nonnegative_dissipation":bool(20e6*rate>=0)}
    manufactured=[dict(id="fixture",mask="SUPPORTED",depth_m=10,
                     surface_geocentric_radius_m=100,absolute_pressure_Pa=200,
                     flux_W_m2=.1,source_area_m2=10,target_area_m2=8),
                  {"id":"excluded","mask":"D12_EXCLUDED"},{"id":"unknown","mask":"UNKNOWN"}]
    save(path,dict(profile=dict(pressure_Pa=pressure.tolist(),adiabatic_with_boundary=assembled.tolist(),
                   stratified=stratified.tolist(),static_no_radial_solve=True,rho=rho,Cp=cp,alpha=alpha,
                   relative_span_dP=.025,authority_scope="local 40 GPa candidate only"),
              conductive_fixture=thermal,latent_fixture=latent,heat_half_life_ratio={k:heat_w(k,1,year)/rate for k,(year,rate) in NUCLIDES.items()},
              creep_fixture=mechanics,G43_fixture=g43_transfer(manufactured),G43_actual_admitted=False))


if __name__=="__main__":
    run(Path(sys.argv[1]))
