"""Evaluate pinned alphaMELTS mode 2 with no fractionation or fO2 buffer."""
from r6env import HERE,Path,Executor,Task,save
import json
import numpy as np
import sys
import os
import tempfile

ELEMENTS=("Si","Mg","Fe","Al","Ca","Na","O")
M={"Si":28.0855,"Mg":24.305,"Fe":55.845,"Al":26.9815385,
   "Ca":40.078,"Na":22.989769,"O":15.9994}
OXIDES={"SiO2":("Si",1,2),"MgO":("Mg",1,1),"FeO":("Fe",1,1),"Fe2O3":("Fe",2,3),
        "Al2O3":("Al",2,3),"CaO":("Ca",1,1),"Na2O":("Na",2,1)}
BASE=("SiO2","MgO","FeO","Al2O3","CaO","Na2O")
PIN=json.loads((HERE/"provider_pin.json").read_text())["pMELTS"]


def weights_to_elements(weight):
    e=dict.fromkeys(ELEMENTS,0.)
    aliases={k.lower():k for k in OXIDES}
    for label,g in weight.items():
        o=aliases.get(label.lower(),label)
        if o not in OXIDES:
            if abs(g)>1e-10:
                raise ValueError(f"UNEXPECTED_OXIDE:{o}")
            continue
        a,c,d=OXIDES[o]
        denominator=c*M[a]+d*M["O"]
        e[a]+=g*c*M[a]/denominator
        e["O"]+=g*d*M["O"]/denominator
    return np.array([e[k] for k in ELEMENTS])


def evaluate(key):
    from meltsdynamic import MELTSdynamic
    p,t=key
    m=MELTSdynamic(2).engine
    names=list(m.status.endmembers["bulk"])
    stock={}
    for o,n in zip(BASE,PIN["oxide_stock_mol"]):
        a,c,d=OXIDES[o]
        stock[o]=n*(c*M[a]+d*M["O"])
        m.setBulkComposition(o,stock[o])
    m.pressure=p*1e4
    m.temperature=t
    try:
        base=os.getcwd()
        with tempfile.TemporaryDirectory(prefix="arcana-pmelts-") as location:
            try:
                os.chdir(location)
                m.calcEquilibriumState(1,1)
            finally:
                os.chdir(base)
        if m.status.failed:
            raise ValueError("ALPHAMELTS_FAILED")
        phases=list(m.solidNames)+list(m.liquidNames)
        total=sum(m.mass[ph] for ph in phases)
        if not phases or total<=0:
            raise ValueError("EMPTY_ASSEMBLAGE")
        check=[]
        for ph in phases:
            fractions=[float(x)*m.mass[ph]/100 for x in m.dispComposition[ph]]
            check.append(weights_to_elements(dict(zip(names,fractions,strict=True))))
        want=weights_to_elements(stock)
        err=float(max(abs(sum(check)-want))/sum(want))
        G,H,S,Cp=[sum(float(getattr(m,k)[ph]) for ph in phases) for k in ("g","h","s","cp")]
        return dict(P_GPa=p,T_C=t,phase_mass_g={k:m.mass[k] for k in phases},
                    melt=sum(m.mass[ph] for ph in m.liquidNames)/total,
                    G_J=G,H_J=H,S_J_K=S,Cp_frozen_J_K=Cp,
                    thermodynamic_identity=abs(H-G-(t+273.15)*S)/max(abs(H),abs(G),1),
                    balance_relative=err,balance_pass=err<=PIN["balance"])
    except Exception as e:
        return dict(P_GPa=p,T_C=t,error=str(e),balance_pass=False)


def run(destination,edges=False):
    keys=[(p,t) for p in PIN["P_GPa"] for t in PIN["T_C"]]+[(2,t) for t in (1348,1349,1351,1352)]
    if edges:
        keys=[tuple(x) for x in json.loads((HERE/"pmelts_edge_pin.json").read_text())["extra_cases"]]
    with Executor(evaluate,8,len(keys),seconds=160) as ex:
        rows=[r for _,r in ex.map(Task(("pMELTS",*k),k) for k in keys)]
    lookup={(x["P_GPa"],x["T_C"]):x for x in rows}
    controls=[]
    for h in (1,2):
        if edges:
            break
        a,b=lookup[2,1350-h],lookup[2,1350+h]
        if "H_J" in a and "H_J" in b:
            controls.append(dict(delta_K=h,Cp_reactive_J_K=(b["H_J"]-a["H_J"])/(2*h),
                                 S_from_G_J_K=-(b["G_J"]-a["G_J"])/(2*h)))
    save(destination,dict(rows=rows,finite_differences=controls,mode=2,
                          melt_path_admitted=False,deep_mantle_admitted=False))


if __name__=="__main__":
    run(Path(sys.argv[1]),edges=len(sys.argv)>2 and sys.argv[2]=="edges")
