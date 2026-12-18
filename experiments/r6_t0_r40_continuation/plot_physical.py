"""Generate physical temporal progress and uncertainty plots from the ledger."""
import csv
import json
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from global_initialization import SECONDS_PER_YEAR
YEAR=SECONDS_PER_YEAR

def main(work,output):
    p=work/"physical_campaign"
    source=p/"result.json" if (p/"result.json").exists() else p/"progress.json"
    r=json.loads(source.read_text());a=r["accepted"]
    times=np.array([row["clock_s"]/YEAR for row in a]);dt=np.array([row["dt_s"]/YEAR for row in a])
    wall=np.array([row["trial_wall_s"]+row["checkpoint_wall_s"] for row in a])
    errors=np.array([row["local_error"]["stress_increment_relative"] for row in a])
    uncertainty={mode:np.array([row["uncertainty"][mode]["stress_relative_L2"] for row in a]) for mode in ("lower_viscosity","upper_viscosity")}
    areas={mode:np.array([row["uncertainty"][mode]["area_relative_max"] for row in a]) for mode in uncertainty}
    gpe=np.cumsum([sum(x["GPE_change_J"] for x in row["branches"]["nominal"]) for row in a])
    basal=np.cumsum([sum(x["external_basal_driver_work_J"] for x in row["branches"]["nominal"]) for row in a])
    storage=np.cumsum([sum(ref["bytes"] for ref in row["payloads"].values()) for row in r["checkpoints"]])[1:]
    table=[]
    for i,row in enumerate(a):
        reports=[b for steps in row["branches"].values() for b in steps]
        table.append({"index":row["index"],"physical_years":times[i],"dt_years":dt[i],"wall_s":wall[i],
            "checkpoint_bytes":int(sum(v["bytes"] for v in row["payloads"].values())),
            "max_mechanical_relative":max(b["equilibrium_relative"] for b in reports),
            "max_energy_relative":max(b["energy_relative"] for b in reports),
            "max_mass_relative":max(b["mass_relative"] for b in reports),
            "max_constitutive_relative":max(b["constitutive_max_relative"] for b in reports),
            "min_solidus_margin_K":min(b["end_solidus_margin_K"] for b in reports),
            "stress_step_error":errors[i],"lower_stress_uncertainty":uncertainty["lower_viscosity"][i],
            "upper_stress_uncertainty":uncertainty["upper_viscosity"][i],"checkpoint":row["checkpoint"]})
    with (output/"physical_steps.csv").open("w") as f:
        writer=csv.DictWriter(f,fieldnames=list(table[0]));writer.writeheader();writer.writerows(table)
    plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.18})
    fig,ax=plt.subplots(2,2,figsize=(11,8),layout="constrained")
    ax[0,0].step(np.r_[0,times],np.r_[dt[0],dt],where="pre",color="#346c91",label="accepted physical slab")
    ax[0,0].set(xlabel="Physical time (years)",ylabel="Timestep (years)",title="Adaptive physical timestep")
    ax[0,1].plot(times,100*uncertainty["lower_viscosity"],"o-",label="Lower effective viscosity")
    ax[0,1].plot(times,100*uncertainty["upper_viscosity"],"s-",label="Upper effective viscosity")
    ax[0,1].set(xlabel="Physical time (years)",ylabel="Stress difference from nominal (%)",title="Propagated rheological uncertainty")
    ax[1,0].plot(times,gpe/1e21,"o-",label="Gravitational potential change")
    ax[1,0].plot(times,basal/1e21,"s-",label="Basal driver work")
    ax[1,0].set(xlabel="Physical time (years)",ylabel="Cumulative energy (10²¹ J)",title="Physical energy postings")
    ax[1,1].plot(times,storage/1e9,"o-",color="#346c91",label="Payload stock")
    ax[1,1].set(xlabel="Physical time (years)",ylabel="Persistent payload (GB)",title="Checkpoint storage and execution")
    second=ax[1,1].twinx();second.plot(times,np.cumsum(wall)/60,"s--",color="#cb6742",label="Accepted-slab wall time")
    second.set_ylabel("Cumulative wall time (min)")
    a1,l1=ax[1,1].get_legend_handles_labels();a2,l2=second.get_legend_handles_labels();ax[1,1].legend(a1+a2,l1+l2,fontsize=8)
    for axis in (ax[0,0],ax[0,1],ax[1,0]):axis.legend(fontsize=8,loc="best")
    fig.suptitle("ARCANA R40 — global authorial thermal-LAB continuum",fontsize=15)
    fig.savefig(output/"physical_evolution.png",dpi=180,metadata={"Software":"ARCANA R40"})
    plt.close(fig)
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
