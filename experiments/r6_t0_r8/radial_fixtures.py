"""Analytic comparison cases and negative EOS controls."""
from pathlib import Path
import json
import math
import sys

from radial import Calls,C,EOS,G,Layer,candidate_preflight,previous,solve

def synthetic(p,t,x):
    return {"inner":5400.,"outer":3400.}[x],1200.,1e11,2e-5

def cert(domain):
    tool=previous()
    return dict(code_sha256=tool.digest(Path(__file__)),symbol="synthetic",
                domain=domain,domain_sha256=tool.state_digest(domain))

def run(dest):
    bridge=previous()
    anchor=dict(support_id="UNBOUND",dependencies={})
    state=dict(**anchor,payload=anchor,state_id=bridge.state_digest(anchor),
               contract_sha256=bridge.digest(bridge.ORIGINAL))
    domain=dict(p_pa=[-2e9,1e11],t_k=[600,1800],composition_ids=["inner","outer"])
    targets_P, targets_T, R = 1e8,1200.,1e6
    results=[]
    # Exact pressure for a constant-density layered sphere, and adiabatic
    # temperature integral for an EOS with alpha/rho/cp constant in each layer.
    for name, spec in (("uniform",[(1.,"outer","isothermal")]),
                       ("two_layer",[(.55,"inner","adiabat"),(1.,"outer","adiabat")])):
        mass=delta=logT=0.
        t=0.
        for edge,x,thermal in spec:
            r=R*edge
            rho,cp,_,alpha=synthetic(0,0,x)
            k=4*math.pi*rho/3
            dp=G*rho*(k*(r*r-t*t)/2+((mass-k*t**3)*(1/t-1/r) if t else 0.))
            delta+=dp
            logT+=alpha/(rho*cp)*dp if thermal=="adiabat" else 0.
            mass+=k*(r**3-t**3)
            t=r
        targets=dict(mass=mass,surface_pressure=targets_P,surface_temperature=targets_T,
                     radius=R,surface_g=G*mass/R**2)
        vals=[]
        for resolution in (12,24):
            budget=Calls()
            eos=EOS(synthetic,cert(domain),budget)
            layers=[Layer(e,x,eos,mode) for e,x,mode in spec]
            r=solve(layers,targets,(R*.98,(targets_P+delta)*1.03,targets_T*1.02),resolution)
            r["calls"]=budget.count
            r["central_pressure_relative"]=abs(r["central_pressure"]/(targets_P+delta)-1)
            r["expected_central_T"]=targets_T*math.exp(logT)
            r["central_temperature_relative"]=abs(r["central_temperature"]/r["expected_central_T"]-1)
            vals.append(r)
        fine=vals[-1]
        limits=dict(mass=1e-6,radius=1e-6,g=1e-6,surface_pressure=1e-9,
                    surface_temperature=1e-9,hydrostatic=1e-5,interfaces=1e-9)
        passed=(all(fine["checks"][k]<=v for k,v in limits.items())
                and max(fine["central_pressure_relative"],fine["central_temperature_relative"])<=1e-9
                and abs(vals[0]["radius"]/fine["radius"]-1)<1e-5)
        results.append(dict(name=name,levels=vals,passed=passed))
    d=dict(domain,axes=[[0.,1e9,2e9],[600,1200,1800]],
           cells={x:[[True,False],[False,True]] for x in domain["composition_ids"]})
    negatives={}
    for name,operation in (
            ("internal_gap",lambda:EOS(synthetic,cert(d),Calls())(1.5e9,1000,"outer")),
            ("code_digest",lambda:EOS(synthetic,dict(cert(domain),code_sha256="0"*64),Calls())),
            ("wrong_composition",lambda:EOS(synthetic,cert(domain),Calls())(1e9,1000,"unbound"))):
        try:
            operation()
        except ValueError as exc:
            negatives[name]=str(exc)
    report=dict(fixtures=results,negative=negatives,
                real_candidate=candidate_preflight(dest.parent,state,[dict(p_pa=1e9,t_k=1200,composition_id="unbound")]))
    with dest.open("x") as f:
        json.dump(report,f,indent=2,allow_nan=False); f.write("\n")
    if not all(v["passed"] for v in results) or len(negatives)!=3:
        raise ValueError("MANUFACTURED_FAILURE")

if __name__=="__main__":
    run(Path(sys.argv[1]))
