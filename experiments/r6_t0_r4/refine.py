"""Refine P–T–X cross-sections only at currently unresolved node pairs."""
from mantle import state,pair,C
from context import Executor,Path,Task,save
import json
import sys


def run(root):
    config=json.loads(Path(__file__).with_name("ptx_addendum.json").read_text())
    previous=json.loads((root/"domain.json").read_text())
    values={tuple(v["input"]):v for v in previous["rows"]}
    budget=config["max_new_state_solves"]
    pending={}
    groups=[]
    def inspect(a,b,axis):
        ra=pair(*(values[(*a,s)] for s in C["seeds"]))
        rb=pair(*(values[(*b,s)] for s in C["seeds"]))
        if ra["phases"]==rb["phases"] and ra["pass"]==rb["pass"]:
            return
        midpoint=tuple(x if x==y else (x+y)/2 for x,y in zip(a,b,strict=True))
        groups.append((a,b,midpoint,axis))
        for s in C["seeds"]:
            key=(*midpoint,s)
            if key not in values:
                pending[key]=None
    for p in C["baseline_knots_GPa"]:
        for v in C["providers"]:
            for x in (C["Fe_molar_fractions"] if v=="SLB_2011" else [.15]):
                inspect((v,p,1550+4*p,x),(v,p,1725+4*p,x),"T")
        for t in (1550+4*p,1725+4*p):
            for a,b in zip(C["Fe_molar_fractions"],C["Fe_molar_fractions"][1:]):
                inspect(("SLB_2011",p,t,a),("SLB_2011",p,t,b),"X_Fe")
    keys=list(pending)[:budget]
    if len(values)+len(keys)>config["combined_max_state_solves"]:
        raise ValueError("AGGREGATE_BUDGET")
    with Executor(state,8,budget,seconds=config["wall_s"]) as ex:
        for key,(_,computed) in zip(keys,ex.map(Task(("ptx",*k),k) for k in keys),strict=True):
            values[key]=computed
    results=[]
    for low,high,mid,axis in groups:
        ends=[pair(*(values[(*point,s)] for s in C["seeds"])) if all((*point,s) in values for s in C["seeds"]) else None
              for point in (low,mid,high)]
        results.append(dict(axis=axis,inputs=[low,mid,high],status=ends))
    save(root/"cross_sections.json",dict(refined_samples=results,new_solves=len(keys),
        new_states=[dict(input=k,**values[k]) for k in keys],supported_domain_continuous=False))


if __name__=="__main__":
    run(Path(sys.argv[1]))
