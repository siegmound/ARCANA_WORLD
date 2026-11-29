"""Layered, static pressure/mass shooting with checked EOS calls."""
from dataclasses import dataclass
from pathlib import Path
import inspect
import json
import math
import threading
import time

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

ROOT = Path(__file__).resolve().parent
G = 6.67430e-11
C = json.loads((ROOT/"contract.json").read_text())

def previous():
    import sys
    folder=str(ROOT.parent/"r6_t0_r7")
    if folder not in sys.path:
        sys.path.insert(0,folder)
    import admission
    return admission

@dataclass(frozen=True)
class Layer:
    edge: float
    composition: str
    eos: object
    thermal: str

class Calls:
    def __init__(self):
        self.count = 0
        self.lock = threading.Lock()
        self.until = time.monotonic() + 120

    def take(self):
        with self.lock:
            if self.count >= C["budgets"]["radial_eos_calls_per_variant"] or time.monotonic() >= self.until:
                raise ValueError("EOS_BUDGET")
            self.count += 1

class EOS:
    def __init__(self, fn, certificate, budget):
        path = Path(inspect.getfile(fn))
        tool = previous()
        if (tool.digest(path) != certificate["code_sha256"]
                or fn.__qualname__ != certificate["symbol"]
                or tool.state_digest(certificate["domain"]) != certificate["domain_sha256"]):
            raise ValueError("EOS_IMPLEMENTATION_OR_DOMAIN_SHA")
        self.fn, self.domain, self.budget = fn, certificate["domain"], budget

    def __call__(self, p, t, x):
        self.budget.take()
        d=self.domain
        if (x not in d["composition_ids"] or not d["p_pa"][0] <= p <= d["p_pa"][1]
                or not d["t_k"][0] <= t <= d["t_k"][1]):
            raise ValueError("EOS_DOMAIN")
        if "cells" in d:
            axes = d["axes"]
            i,j = [max(0,min(len(a)-2,int(np.searchsorted(a,y,side="right")-1)))
                   for a,y in zip(axes,(p,t),strict=True)]
            if not(axes[0][i]<=p<=axes[0][i+1] and axes[1][j]<=t<=axes[1][j+1]
                   and d["cells"][x][i][j]):
                raise ValueError("EOS_INTERNAL_GAP")
        rho,cp,kt,alpha=self.fn(p,t,x)
        if not all(math.isfinite(a) for a in (rho,cp,kt,alpha)) or min(rho,cp,kt)<=0:
            raise ValueError("EOS_PROPERTIES")
        return rho,cp,alpha

def integrate(layers, params, m_scale, p_scale, resolution):
    radius, pressure, temp = params
    y = [pressure/p_scale,0.,temp]
    pieces = []
    inner = 0.
    for layer in layers:
        def rhs(z, y):
            p,m,T = y
            rho,cp,alpha=layer.eos(p*p_scale,T,layer.composition)
            dp = -G*m*m_scale*rho/(radius*z*z) if z>0 else 0.
            dt = alpha*T/(rho*cp)*dp if layer.thermal == "adiabat" else 0.
            return (dp/p_scale,4*math.pi*radius**3*z*z*rho/m_scale,dt)

        if layer.thermal not in ("adiabat","isothermal") or not inner<layer.edge<=1:
            raise ValueError("LAYER_CONTRACT")
        piece=solve_ivp(rhs,(inner,layer.edge),y,rtol=2e-12,atol=1e-13,
                        method="DOP853",max_step=(layer.edge-inner)/resolution,dense_output=True)
        if not piece.success:
            raise ValueError("INTEGRATION")
        pieces.append((layer,inner,piece))
        y=piece.y[:,-1]
        inner=layer.edge
    if inner!=1.:
        raise ValueError("MISSING_SURFACE")
    return y, pieces

def solve(layers, targets, seed, resolution):
    m,p,T=targets["mass"],targets["surface_pressure"],targets["surface_temperature"]
    x0=np.array(seed,dtype=float)
    p_scale=G*m*m/(4*math.pi*x0[0]**4)
    def evaluate(z):
        physical=x0*np.exp(z)
        end,_=integrate(layers,physical,m,p_scale,resolution)
        return (end[0]-p/p_scale,end[1]-1.,end[2]/T-1.)
    result=root(evaluate,np.zeros(3),tol=1e-10,options={"maxfev":36})
    if np.linalg.norm(evaluate(result.x),ord=np.inf)>1e-11:
        raise ValueError("BOUNDARY_SHOOTING")
    x=x0*np.exp(result.x)
    end,pieces=integrate(layers,x,m,p_scale,resolution)
    R=x[0]
    # Independent shell midpoint density and exact gravity integral for constant shell density.
    found_mass=0.
    pressure_error=total_drop=0.
    interfaces=[]
    lower=None
    for layer,a,piece in pieces:
        nodes=np.linspace(a,layer.edge,resolution+1)
        if lower is not None:
            interfaces.append(max(abs(piece.y[0,0]-lower[0]),abs(piece.y[1,0]-lower[1]),
                                  abs(piece.y[2,0]-lower[2])/T))
        for j,(z0,z1) in enumerate(zip(nodes[:-1],nodes[1:],strict=True)):
            ppm,_,tm=piece.sol((z0+z1)/2)
            rho,*_=layer.eos(ppm*p_scale,tm,layer.composition)
            r0,r1=R*z0,R*z1
            shell=4*math.pi*rho/3
            # m(r)=(m0-k*r0^3)+k*r^3; integrate G*rho*m(r)/r^2.
            static=found_mass-shell*r0**3
            drop=G*rho*(shell*(r1-r0)*(r1+r0)/2 + (static*(r1-r0)/(r0*r1) if r0 else 0))
            pressures=piece.sol((z0,z1))[0]*p_scale
            pressure_error+=abs(pressures[0]-pressures[1]-drop)
            total_drop+=abs(drop)
            found_mass+=shell*(r1-r0)*(r1*r1+r1*r0+r0*r0)
        lower=piece.y[:,-1]
    mass_error=abs(found_mass/m-1)
    g=G*found_mass/R**2
    return dict(radius=float(R), mass=found_mass, surface_g=g, central_pressure=float(x[1]),
                central_temperature=float(x[2]),
                surface_pressure=float(end[0]*p_scale), surface_temperature=float(end[2]),
                checks=dict(mass=mass_error, radius=abs(R/targets["radius"]-1),
                            g=abs(g/targets["surface_g"]-1),
                            surface_pressure=abs(end[0]*p_scale-p)/max(1.,abs(p)),
                            surface_temperature=abs(end[2]/T-1),
                            hydrostatic=pressure_error/max(1.,total_drop),
                            interfaces=max(interfaces,default=0.)), root_evaluations=int(result.nfev))

def candidate_preflight(authority_root, state, points):
    """Bind to the already ratified gate. Planetary budget is zero in this campaign."""
    verdict=previous().preflight("T0-R",authority_root,state,points)
    return dict(verdict, planetary_calls=0)

def stock_postflight(bulk, reservoirs, oxygen_demand, water_mass, isotopes):
    """Independent audit of numeric stock evidence bound to the candidate state."""
    if len(reservoirs)!=5 or set(reservoirs)!={"core","mantle","crust","hydrosphere","atmosphere"}:
        raise ValueError("RESERVOIR_SET")
    if any(set(row)!=set(bulk) for row in reservoirs.values()):
        raise ValueError("STOCK_COMPONENTS")
    amounts=[*bulk.values(),*(v for row in reservoirs.values() for v in row.values())]
    if not all(math.isfinite(x) and x>=0 for x in amounts):
        raise ValueError("NONPHYSICAL_STOCK")
    error=max(abs(math.fsum(y[e] for y in reservoirs.values())-v)/max(v,1e-30) for e,v in bulk.items())
    tolerance=1e-10
    redox = {}
    for region in ("mantle","crust"):
        demand=oxygen_demand[region]
        if not math.isfinite(demand) or demand<0:
            raise ValueError("UNBOUND_REDOX")
        redox[region]=reservoirs[region]["O"]-demand
    if not math.isfinite(water_mass) or water_mass<0:
        raise ValueError("UNBOUND_WATER")
    ocean=reservoirs["hydrosphere"]
    water={e:ocean[e]-needed for e,needed in (("H",water_mass*2.01588/18.01528),
                                             ("O",water_mass*15.9994/18.01528))}
    ceilings={}
    for region,parents in isotopes.items():
        for element,members in parents.items():
            if any(not math.isfinite(v) or v<0 for v in members.values()):
                raise ValueError("UNBOUND_ISOTOPE")
            ceilings[f"{region}/{element}"]=reservoirs[region][element]-math.fsum(members.values())
    return dict(element_error=error,oxygen_residual=redox,water_residual=water,isotope_parent_residual=ceilings,
                source_mass_error=abs(math.fsum(bulk.values())-1),
                passed=(error<=tolerance and abs(math.fsum(bulk.values())-1)<=tolerance
                        and all(x>=-tolerance for x in (*redox.values(),*water.values(),*ceilings.values()))))

def run_certified(authority_root, state, points, registry, planetary_budget):
    """Future bounded entry point. Both existing authority gates and run budget apply."""
    gate=candidate_preflight(authority_root,state,points)
    if not gate["preflight_pass"] or C["budgets"]["planetary_cases"]<1:
        return {**gate,"executed":False,"admitted":False}
    config=state["payload"]
    planned=config["radial"]
    specs=planned["layers"]
    checks={}
    for spec in specs:
        name=spec["provider_id"]
        fn,certificate=registry[name]
        if previous().state_digest(certificate)!=state["dependencies"]["layer_eos"][name]:
            raise ValueError("UNBOUND_LAYER_EOS")
        if spec["thermal"]!="adiabat":
            raise ValueError("UNBOUND_THERMAL_MODEL")
        checks[name]=(fn,certificate)
    # An externally owned atomic reservation is required for a future campaign.
    planetary_budget.reserve(1)
    results=[]
    for n in (24,48):
        counter=Calls()
        layers=[Layer(s["outer_radius_fraction"],s["composition_id"],
                      EOS(*checks[s["provider_id"]],counter),s["thermal"]) for s in specs]
        results.append(solve(layers,planned["targets"],planned["seed"],n))
    stock_gate=stock_postflight(**config["stock_postflight"])
    fine,coarse=results[1],results[0]
    refinement=max(abs(fine[k]/coarse[k]-1.) for k in ("mass","radius","surface_g","central_pressure"))
    # Separate source certificates must provide interface and uncertainty evidence.
    return {**gate,"executed":True,"planetary_calls":1,"results":results,"stock":stock_gate,
            "refinement_relative":refinement,"admitted":False}
