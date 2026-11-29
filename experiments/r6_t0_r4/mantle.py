"""Adaptive fixed-stock mantle slices and re-equilibrated response functions."""
from context import CON, Executor, Task, Path, save
from chemistry import Pool, NoBudget, solve, Rgas, atomic_masses
import json
import sys
import time
import numpy as np

C=CON["mantle"]


def state(key):
    version,p,t,x,seed=key
    pool=Pool(version,NoBudget())
    total=sum(pool.b[:2])
    pool.b[:2]=[total*(1-x),total*x]
    try:
        candidate=solve(pool,p*1e9,t,seed)
        if not candidate["pass_local"]:
            return candidate
        units={k:0. for k in ("G","H","S","V","Cp","dVdT","minus_dVdP")}
        for phase in candidate["phases"]:
            group=next(g for g in pool.groups if g["name"]==phase["name"])
            amounts=np.zeros(len(group["allowed"]))
            amounts[phase["endmember_indices"]]=phase["amounts"]
            n=sum(amounts)
            physical=pool.phase_values(group,amounts,properties=True)
            v=n*physical["molar_volume"]
            for key,field in (("G","molar_gibbs"),("S","molar_entropy"),("H","molar_enthalpy"),
                              ("Cp","molar_heat_capacity_p")):
                units[key]+=n*physical[field]
            units["V"]+=v
            units["dVdT"]+=v*physical["thermal_expansivity"]
            units["minus_dVdP"]+=v/physical["isothermal_bulk_modulus_reuss"]
        mass=sum(a*atomic_masses[e] for a,e in zip(pool.b,["Mg","Fe","Si","Al","Ca","Na"],strict=True))
        mass+=pool.bulkO*atomic_masses["O"]
        identity=abs(units["H"]-units["G"]-t*units["S"])/max(abs(units["H"]),abs(units["G"]),1)
        gibbs_check=abs(units["G"]-candidate["G_RT"]*Rgas*t)/max(abs(units["G"]),1.)
        candidate.update(extensive=units,identity=identity,density=mass/units["V"],stock_mass_kg=mass,
                         property_pass=identity<=1e-10 and gibbs_check<=1e-10 and units["Cp"]>0
                         and units["V"]>0 and units["minus_dVdP"]>0)
    except Exception as exc:
        return dict(error=repr(exc),pass_local=False)
    return candidate


def amounts(row):
    result={}
    for phase in row["phases"]:
        for j,n in zip(phase["endmember_indices"],phase["amounts"],strict=True):
            key=phase["name"],j
            result[key]=result.get(key,0.)+n
    return result


def pair(a,b):
    if not all(r.get("pass_local") and r.get("property_pass") for r in (a,b)):
        return {"pass":False,"phases":None}
    va,vb=amounts(a),amounts(b)
    delta=sum(abs(va.get(k,0)-vb.get(k,0)) for k in va.keys()|vb.keys())
    gap=abs(a["G_RT"]-b["G_RT"])/max(abs(a["G_RT"]),1)
    return dict(passed=gap<=C["G_gap"] and delta<=C["phase_amount_L1"],G_gap=gap,amount_L1=delta,
                phases=sorted({name for (name,_),n in va.items() if n>1e-5}),
                **{"pass":gap<=C["G_gap"] and delta<=C["phase_amount_L1"]})


def pressure_response(center, side, p,t):
    props=center["extensive"]
    Tp,Tm,Pp,Pm=side
    cp=(Tp["H"]-Tm["H"])/(2*t)
    vt=(Tp["V"]-Tm["V"])/(2*t)
    vp=(Pp["V"]-Pm["V"])/(2*p)
    sp=(Pp["S"]-Pm["S"])/(2*p)
    dgp=(Pp["G"]-Pm["G"])/(2*p)
    dgt=(Tp["G"]-Tm["G"])/(2*t)
    def diff(a,b):
        return abs(a-b)/max(abs(a),abs(b),1e-20)
    return dict(Cp=cp,alpha=vt/props["V"],KT=-props["V"]/vp if vp<0 else None,
                Maxwell=diff(vt,-sp),envelope_V=diff(dgp,props["V"]),envelope_S=diff(dgt,-props["S"]))


def run(dest):
    starts=time.perf_counter()
    profiles={"warm":1725,"cool":1550}
    values={}
    with Executor(state,16,C["max_state_solves"],seconds=C["max_seconds"]) as ex:
        def batch(keys):
            keys=list(dict.fromkeys(k for k in keys if k not in values))
            if len(keys)>ex.budget.remaining.value:
                raise RuntimeError("FROZEN_STATES_BUDGET")
            for k,(_,r) in zip(keys,ex.map(Task(("mantle",*k),k) for k in keys),strict=True):
                values[k]=r
        def identities(version,path,x,p):
            return [(version,p,profiles[path]+4*p,x,seed) for seed in C["seeds"]]
        def status(group,p):
            return pair(*(values[key] for key in identities(*group,p)))
        groups=[(v,path,x) for v in C["providers"] for path in profiles
                for x in (C["Fe_molar_fractions"] if v=="SLB_2011" else [.15])]
        points={g:list(C["baseline_knots_GPa"]) for g in groups}
        for depth in range(1+C["adaptive_levels"]):
            batch(key for group in groups for p in points[group] for key in identities(*group,p))
            if depth==C["adaptive_levels"]:
                break
            for group in groups:
                p=points[group]
                tags=[status(group,step) for step in p]
                inserts=[(lo+hi)/2 for lo,hi,a,b in zip(p,p[1:],tags,tags[1:])
                         if hi-lo>C["min_bracket_GPa"] and
                         (a["pass"]!=b["pass"] or a["phases"]!=b["phases"])]
                points[group]=sorted(p+inserts)
        transitions=[]
        for group in groups:
            p=points[group]
            for a,b in zip(p,p[1:]):
                x,y=status(group,a),status(group,b)
                classification=("unqualified" if not x["pass"] or not y["pass"]
                                else "transition_bracket" if x["phases"]!=y["phases"] else "sampled_same_assemblage")
                transitions.append(dict(group=group,bracket_GPa=[a,b],low=x,high=y,classification=classification))
        response_jobs=[]
        for p in C["response"]["probe_GPa"]:
            group=("SLB_2011","warm",.15)
            center=identities(*group,p)[0]
            _,_,t,x,s=center
            for dp,dt in zip(C["response"]["P_steps_GPa"],C["response"]["T_steps_K"],strict=True):
                offsets=[(group[0],q,T,x,s) for q,T in [(p,t+dt),(p,t-dt),(p+dp,t),(p-dp,t)]]
                response_jobs.append((p,dp,dt,center,offsets))
        batch(k for _,_,_,center,offsets in response_jobs for k in [center,*offsets])
        responses={}
        for p,dp,dt,center,offsets in response_jobs:
            row=values[center]
            if not all(values[k].get("property_pass") for k in [center,*offsets]):
                responses.setdefault(p,[]).append({"error":"STENCIL_INADMISSIBLE"})
                continue
            a=pressure_response(row,[values[k]["extensive"] for k in offsets],dp*1e9,dt)
            a["adiabatic_dTdP_K_Pa"]=center[2]*a["alpha"]*row["extensive"]["V"]/a["Cp"]
            responses.setdefault(p,[]).append(a)
        for p,rows in responses.items():
            center=values[identities("SLB_2011","warm",.15,p)[0]]
            if any("error" in r for r in rows):
                continue
            a,b=rows
            prop=center["extensive"]
            frozen=dict(Cp=prop["Cp"],alpha=prop["dVdT"]/prop["V"],KT=prop["V"]/prop["minus_dVdP"])
            b["frozen"]=frozen
            if not all(r[k] is not None for r in rows for k in frozen):
                b["pass"]=False
                continue
            convergence=max(abs(a[k]-b[k])/max(abs(a[k]),abs(b[k]),1e-20) for k in frozen)
            b["reaction_contribution"]={k:b[k]-v for k,v in frozen.items()}
            b["step_difference"]=convergence
            b["pass"]=(b["Cp"]>0 and b["KT"]>0 and convergence<=C["response"]["relative_step_convergence"]
                        and b["Maxwell"]<=C["response"]["maxwell_relative"]
                        and max(b["envelope_V"],b["envelope_S"])<=C["response"]["envelope_relative"])
    save(dest/"domain.json",{"rows":[dict(input=k,**v) for k,v in values.items()],
                            "intervals":transitions,"response":responses,"wall_s":time.perf_counter()-starts,
                            "executed":len(values),"radial_allowed":False})


if __name__=="__main__":
    run(Path(sys.argv[1]))
