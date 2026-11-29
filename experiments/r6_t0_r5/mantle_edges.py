from env import CON,Executor,Task,Path,save
from mantle import state,pair
import sys


def dry_solidus(p):
    if not 1<=p<=3:
        raise ValueError("SCREEN_DOMAIN")
    return 1358.85+132.9*p-5.1*p*p


def run(path):
    c=CON["mantle"]
    keys=[("SLB_2011",p,t,.15,s) for p in c["pressures_GPa"]
          for t in (1550+4*p,1725+4*p) for s in c["seeds"]]
    with Executor(state,16,c["max_solves"],seconds=c["seconds"]) as ex:
        new={k:r for k,(_,r) in zip(keys,ex.map(Task(("edge",*k),k) for k in keys),strict=True)}
    rows=[]
    for v,p,t,x in dict.fromkeys(k[:-1] for k in keys):
        states=[new[(v,p,t,x,s)] for s in c["seeds"]]
        result=pair(*states)
        solidus=dry_solidus(p) if p<=3 else None
        rows.append(dict(P_GPa=p,T_K=t,Fe_fraction=x,solid_only=result,seeds=states,
                         dry_terrestrial_reference_K=solidus,
                         external_melting_screen="POTENTIAL_MELT" if solidus and t>=solidus
                         else "BELOW_DRY_REFERENCE" if solidus else "OUTSIDE_SCREEN",
                         true_melt_qualified=False))
    save(path,dict(states_used=len(new),samples=rows,
                   continuous_surface_support=False,deep_beyond_150_GPa=False,melt_provider=False))


if __name__=="__main__":
    run(Path(sys.argv[1]))
