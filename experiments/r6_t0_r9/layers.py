"""Mass-coordinate shooting for compressible layered synthetic states."""
from dataclasses import dataclass
import hashlib
import inspect
import math
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.optimize import root

G=6.67430e-11

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

@dataclass(frozen=True)
class Layer:
    name: str
    mass_fraction: float
    provider: object
    interface_drop_k: float = 0.
    boundary_layer_gradient: float = 0.
    contact_resistance_m2_K_W: float | None = None
    contact_flux_W_m2: float | None = None

    @property
    def drop(self):
        r,flux=self.contact_resistance_m2_K_W,self.contact_flux_W_m2
        if r is None and flux is None:
            return self.interface_drop_k
        if (r is None or flux is None or not math.isfinite(r+flux)
                or r<0 or flux<0 or self.interface_drop_k!=0):
            raise ValueError("CONTACT_AUTHORITY")
        return r*flux

class Provider:
    def __init__(self, fn, root_dir, dependencies, domains, budget):
        self.fn,self.domains,self.budget=fn,domains,budget
        root_dir=root_dir.resolve()
        implementation=Path(inspect.getfile(fn)).resolve()
        if not implementation.is_relative_to(root_dir):
            raise ValueError("PROVIDER_PATH")
        if implementation.relative_to(root_dir).as_posix() not in dependencies:
            raise ValueError("MISSING_IMPLEMENTATION_DIGEST")
        for name,sha in dependencies.items():
            p=(root_dir/name).resolve()
            if not p.is_relative_to(root_dir) or digest(p)!=sha:
                raise ValueError("PROVIDER_DEPENDENCY_DIGEST")

    def __call__(self,p,T,name):
        self.budget[0]-=1
        if self.budget[0]<0:
            raise ValueError("EOS_BUDGET")
        scope=self.domains[name]
        if not (scope["P"][0]<=p<=scope["P"][1] and scope["T"][0]<=T<=scope["T"][1]):
            raise ValueError("PROVIDER_DOMAIN")
        if any(a<p<b and c<T<d for a,b,c,d in scope.get("P_T_holes",[])):
            raise ValueError("PROVIDER_GAP")
        rho,cp,alpha=self.fn(p,T,name)
        if min(rho,cp)<=0 or not all(map(math.isfinite,(rho,cp,alpha))):
            raise ValueError("PROVIDER_STATE")
        return rho,cp,alpha

def integrate(layers,mass,r0,p0,guess,h):
    previous=np.array([0.,guess[0]/p0,guess[1]],dtype=float)
    cumulative=0.
    pieces=[]
    if not math.isclose(math.fsum(v.mass_fraction for v in layers),1.,abs_tol=1e-14):
        raise ValueError("RESERVOIR_MASS_FRACTIONS")
    for index,layer in enumerate(layers):
        if layer.mass_fraction<=0 or layer.drop<0:
            raise ValueError("LAYER")
        start=cumulative**(1/3)
        cumulative+=layer.mass_fraction
        end=cumulative**(1/3)
        before=previous.copy()
        if index:
            previous[2]-=layer.drop
        def rhs(s,y):
            v,P,T=y
            rho,cp,alpha=layer.provider(P*p0,T,layer.name)
            dv=9*mass*s*s/(4*math.pi*r0**3*rho)
            if s==0:
                dp=0.
            else:
                if v<=0: raise ValueError("INNER_RADIUS")
                dp=-3*G*mass**2*s**5/(4*math.pi*r0**4*v**(4/3))
            return (dv,dp/p0,alpha*T*dp/(rho*cp)+layer.boundary_layer_gradient)
        ode_start=start
        if index==0:
            ode_start=1e-5
            rho,cp,alpha=layer.provider(previous[1]*p0,previous[2],layer.name)
            A=3*mass/(4*math.pi*r0**3*rho)
            delta=-3*G*mass**2*ode_start**2/(8*math.pi*r0**4*A**(4/3))
            previous=np.array([A*ode_start**3,previous[1]+delta/p0,
                               previous[2]+alpha*previous[2]*delta/(rho*cp)
                               +layer.boundary_layer_gradient*ode_start])
        report=solve_ivp(rhs,(ode_start,end),previous,rtol=5e-12,atol=(1e-15,1e-13,1e-8),
                         first_step=min(ode_start/5,end-ode_start),max_step=(end-start)/h,
                         dense_output=True,method="DOP853")
        if not report.success:
            raise ValueError("R9_IVP")
        pieces.append((report,layer,start,end,before))
        previous=report.y[:,-1].copy()
    return previous,pieces

def shoot(layers,mass,surface,seed,resolution):
    r0,p0,t0=seed
    target_P,target_T=surface
    scale=max(abs(p0),1.)
    def at(z):
        return integrate(layers,mass,r0,scale,(p0+z[0]*scale,t0+z[1]*t0),resolution)
    def equation(z):
        end,_=at(z)
        return [end[1]-target_P/scale,end[2]/target_T-1.]
    fit=root(equation,np.zeros(2),tol=1e-10)
    if np.linalg.norm(equation(fit.x),ord=np.inf)>1e-10:
        raise ValueError("R9_SHOOTING")
    end,pieces=at(fit.x)
    out=[]
    for k,(p,layer,start,finish,before) in enumerate(pieces):
        a,b=p.sol((max(start,p.t[0]),finish))[0]
        if k==0: a=0.
        left,right=r0*np.cbrt([a,b])
        def density(r):
            from scipy.optimize import brentq
            if (r/r0)**3<=p.y[0,0]:
                return layer.provider(before[1]*scale,before[2],layer.name)[0]
            s=brentq(lambda m:p.sol(m)[0]-(r/r0)**3,p.t[0],finish,xtol=1e-14)
            _,P,T=p.sol(s)
            return layer.provider(P*scale,T,layer.name)[0]
        integrated=quad(lambda r:4*math.pi*r*r*density(r),left,right,epsabs=1e10,epsrel=2e-10)[0]
        out.append(dict(name=layer.name,r_left=float(left),r_right=float(right),
                        integrated_mass=float(integrated),target_mass=layer.mass_fraction*mass,
                        interface_pressure_jump=float((p.y[1,0]-before[1])*scale) if k else 0.,
                        interface_temperature_error=float(p.y[2,0]-before[2]+layer.drop) if k else 0.,
                        outer_temperature=float(p.y[2,-1])))
    radius=r0*np.cbrt(end[0])
    return dict(radius=float(radius),gravity=G*mass/radius**2,central_pressure=float(p0+fit.x[0]*scale),
                 central_temperature=float(t0+fit.x[1]*t0),surface_pressure=float(end[1]*scale),
                 surface_temperature=float(end[2]),layers=out)
