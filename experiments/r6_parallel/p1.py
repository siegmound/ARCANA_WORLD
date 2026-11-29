"""Parallel independent states and ordered pseudocompound/phase evaluations."""
from local import Executor, Task
from setup import CONTRACT, save, metrics, Path
from chemistry import solve, price_phase, Pool, NoBudget
from base import ROOT
import numpy as np
import cProfile
import json
import time
import sys

pools = {}


def item(payload):
    mode, version, p, t, *args = payload
    if mode == "state":
        try:
            return solve(Pool(version, NoBudget()), p, t, *args)
        except Exception as exc:
            return {"error": repr(exc), "pass_local": False}
    key = version, p, t
    if key not in pools:
        pool = Pool(version, NoBudget())
        if len(pools) >= 4:
            pools.pop(next(iter(pools)))
        pool.set_state(p,t)
        pools[key] = pool
    pool = pools[key]
    if mode == "column":
        j,x = args
        return pool.phase_values(pool.groups[j],x)[0]
    if mode == "batch":
        j,xs = args
        return [pool.phase_values(pool.groups[j],x)[0] for x in xs]
    return price_phase(pool,*args)


def parity(expected, actual):
    if expected["pass_local"] != actual["pass_local"]:
        return False
    if "error" in expected:
        return expected["error"] == actual.get("error")
    if len(expected["phases"]) != len(actual["phases"]):
        return False
    for a,b in zip(expected["phases"],actual["phases"]):
        if a["name"] != b["name"] or a["endmember_indices"] != b["endmember_indices"]:
            return False
        if np.linalg.norm(np.array(a["amounts"])-b["amounts"],1) > 1e-4:
            return False
    return (abs(expected["G_RT"]-actual["G_RT"])/max(abs(expected["G_RT"]),1) <= 1e-8
            and expected["rounds"] == actual["rounds"]
            and expected["phase_prices"] == actual["phase_prices"])


def diagnose():
    pool = Pool("SLB_2024",NoBudget())
    bad = []
    for p in (25,50,75,100,125,150):
        for t in (1800,2000,2200):
            failures = {}
            for name,m in pool.endmembers.items():
                m.set_state(p*1e9,t)
                try:
                    assert m.molar_volume > 0 and np.isfinite(m.molar_gibbs)
                except Exception as exc:
                    failures[name] = str(exc)
            bad.append(dict(P_GPa=p,T_K=t,failures=failures))
    return bad


def oracle_states():
    oracle = []
    for version in CONTRACT["P1"]["provider_versions"]:
        rows=json.loads((ROOT/(version+".json")).read_text())
        for row in rows:
            for seed, ref in zip((11,47),row["states"],strict=True):
                oracle.append(((version,row["P"],row["T"],seed),ref))
    return oracle


def run(dest):
    oracle=oracle_states()
    representative=[]
    for idx in range(64):
        version,p,t,seed = oracle[idx%len(oracle)][0]
        representative.append(Task(("state",idx,version,p,t,seed),("state",version,p,t,seed)))
    rng=np.random.default_rng(1124)
    ptx=[]
    # Bath of independent X evaluations across both provider datasets and qualified P/T states.
    for version,p,t in (("SLB_2011",25e9,2000),("SLB_2011",125e9,2000),("SLB_2024",25e9,2000)):
        pool=Pool(version,NoBudget())
        for j,g in enumerate(pool.groups):
            for _ in range(12):
                xs=rng.dirichlet(np.ones(len(g["allowed"])),64)
                ptx.append(Task(("batch",len(ptx),version,p,t,j),("batch",version,p,t,j,xs)))
    for label,tasks in (("states",representative),("ptx",ptx)):
        reference=None
        for n in CONTRACT["rank_counts"]:
            started=time.perf_counter()
            try:
                with Executor(item,n,len(tasks),serial=n==1) as executor:
                    values=[v for _,v in executor.map(tasks)]
                count=len(tasks)*(64 if label=="ptx" else 1)
                row=metrics(executor,started,count)
                if reference is None:
                    reference=values
                    baseline=row["seconds"]
                ok=(all(parity(oracle[i%len(oracle)][1],x) for i,x in enumerate(values))
                    if label=="states" else np.array_equal(reference,values))
                row.update(parity=bool(ok),speedup=baseline/row["seconds"],
                           efficiency=baseline/row["seconds"]/n)
            except Exception as exc:
                row={"error":repr(exc),"parity":False}
            save(dest/f"{label}_{n}.json",row)
            print(label,n,row.get("seconds"),row["parity"],flush=True)
    profile=cProfile.Profile()
    for task in representative[:3]+ptx[:4]:
        profile.runcall(item,task.payload)
    profile.dump_stats(str(dest/"kernels.prof"))
    qualify_fine(dest)


def qualify_fine(dest):
    oracle=oracle_states()
    started=time.perf_counter()
    with Executor(item,8,100000) as executor:
        batch=0
        def evaluate(kind,payloads):
            nonlocal batch
            batch+=1
            return (value for _,value in executor.map(
                Task((kind,batch,i),(kind,*data)) for i,data in enumerate(payloads)))
        rows=[]
        for (version,p,t,seed),ref in oracle:
            try:
                state=solve(Pool(version,NoBudget()),p,t,seed,evaluate)
            except Exception as exc:
                state={"error":repr(exc),"pass_local":False}
            rows.append({"input":[version,p,t,seed],"parity":parity(ref,state),"state":state})
    save(dest/"fine.json",rows)
    save(dest/"fine_metrics.json",metrics(executor,started,sum(x[0] for x in executor.stats.values())))
    save(dest/"root_diagnostic.json",diagnose())
    path=[("SLB_2011",p*1e9,t,seed) for p,t in [(40,2000),(60,2050),(90,2100),(110,2150)]
          for seed in [11,47]]
    with Executor(item,8,len(path)) as executor:
        states=[value for _,value in executor.map(Task(("profile",*row),("state",*row)) for row in path)]
    save(dest/"conditional_path.json",[{"input":row,"state":state} for row,state in zip(path,states)])


if __name__=="__main__":
    (qualify_fine if len(sys.argv)>2 and sys.argv[2]=="fine" else run)(Path(sys.argv[1]))
