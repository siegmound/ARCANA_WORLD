"""Combine original and narrowly retried evidence and apply frozen admissions."""
from context import CON,Path,save
import json
import math
import sys


def evaluate(root):
    def load(name):
        return json.loads((root/name).read_text())
    original=load("g48/campaign.json")
    families=original["families"]
    rows={n:load(f"g48/{n}.json") for n in sorted(set(sum(families.values(),[])))}
    if not rows["uniform_4x4x4"].get("finite_pass"):
        rows["uniform_4x4x4"]=load("g48/isotropic_retry.json")
    fields=("velocity_L2","pressure_L2","reaction_L2","reaction_Hminus16","DG_residual")
    ratios={}
    for key,names in families.items():
        ratios[key]={}
        for f in fields:
            pair=[rows[n].get(f) for n in names]
            if all(x is not None and x>0 for x in pair):
                ratios[key][f]=[math.log2(a/b) for a,b in zip(pair,pair[1:])]
    c=CON["G48"]
    original_conservation=all(x.get("finite_pass") for x in rows.values())
    iso=all(ratios["isotropic"].get(k+"_L2",[0])[-1]>=v for k,v in c["isotropic_finest_rate"].items())
    amr=all(min(ratios["AMR"].get(k,[0]))>0 for k in ("velocity_L2","pressure_L2","reaction_L2","DG_residual"))
    d=load("mantle/domain.json")
    s=load("mantle/cross_sections.json")
    iron=load("sources/iron.json")
    thermochemistry={
        "state_solves":d["executed"]+s["new_solves"],
        "pointwise_responders":[p for p,rows in d["response"].items() if rows[-1].get("pass")],
        "complete_mantle_domain":False,
        "nonphysical_Fe_benchmark":[row["P_GPa"] for row in iron["crossings"] if row["passed"]],
        "high_pressure_phase_order":all(row["passed"] for row in iron["crossings"]),
        "alloy":False,
        "thermodynamic_partition":False,
    }
    if thermochemistry["state_solves"]>CON["mantle"]["max_state_solves"]:
        raise ValueError("AGGREGATED_THERMO_BUDGET")
    return dict(thermochemistry=thermochemistry,G48=dict(rows=rows,family_log2_ratios=ratios,
        finite_conservation=original_conservation,isotropic_gate=iso,AMR_gate=amr,
        MPI_admitted=original_conservation and iso and amr,MPI_runs=0,native_ASPECT_runs=0),
        radial_runs=0,T0_complete_admitted=False,canonical_epoch_advance=0)


if __name__=="__main__":
    root=Path(sys.argv[1])
    save(root/"ADJUDICATION.json",evaluate(root))
