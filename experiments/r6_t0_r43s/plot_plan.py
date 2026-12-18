"""Generate measured storage/replay trade-off visualizations."""
from pathlib import Path
import sys,json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
def main(work):
    p=json.loads((work/"storage_plan.json").read_text());s=json.loads((work/"sparse_archive_result.json").read_text());m=json.loads((work/"sparse_morton_result.json").read_text());full=json.loads((work/"causal_archive/migration_result.json").read_text())
    fig,ax=plt.subplots(2,2,figsize=(12,9),layout="constrained")
    rows=p["R42_Pareto"]
    ax[0,0].plot([x["worst_conservative_replay_s"]/60 for x in rows],[x["candidate_MSRS_bytes"]/1e9 for x in rows],"o-")
    ax[0,0].scatter([s["policy_replay_bound_s"]/60],[s["packed_bytes"]/1e9],color="green",label="Actual materialized sparse archive")
    ax[0,0].set(xlabel="Worst conservative replay (min)",ylabel="Candidate anchors (GB)",title="Actual R42 retention trade-off");ax[0,0].legend(fontsize=8)
    for horizon in (21_000_000,210_000_000):
        v=[x for x in p["projections"] if x["horizon_years"]==horizon and x["archive_budget_bytes"]==500000000000 and x["event_anchors_per_Ma_scenario"]==0]
        ax[0,1].plot([x["quiet_interval_years"]/1e6 for x in v],[x["anchor_storage_bytes"]/1e9 for x in v],"o-",label=f"{horizon/1e6:.0f} Ma")
    ax[0,1].axhline((500e9-p["existing_custody_bytes"])/1e9,color="red",ls="--",label="Hard cap minus prior custody")
    ax[0,1].set(xscale="log",yscale="log",xlabel="Quiet anchor interval (Ma)",ylabel="Anchor storage (GB)",title="Conditional long-horizon storage");ax[0,1].legend(fontsize=8)
    v=[x for x in p["projections"] if x["horizon_years"]==210000000 and x["archive_budget_bytes"]==500000000000 and x["event_anchors_per_Ma_scenario"]==0]
    ax[1,0].plot([x["quiet_interval_years"]/1e6 for x in v],[x["conditional_replay_s"]/3600 for x in v],"o-")
    ax[1,0].axhline(4,color="r",ls="--",label="4 h maximum execution")
    ax[1,0].set(xscale="log",yscale="log",xlabel="Quiet anchor interval (Ma)",ylabel="Conditional replay wall hours",title="Measured R42 cost extrapolated");ax[1,0].legend(fontsize=8)
    ax[1,1].bar(["R42 original","Full causal","Sparse MSRS","Sparse Morton"],[33.902039606,full["packed_bytes"]/1e9,s["packed_bytes"]/1e9,m["packed_bytes"]/1e9],color=["#5c7285","#71879b","#4c9065","#286a45"])
    ax[1,1].set(ylabel="Compressed physical state data (GB)",title="Actual materialized archive data")
    fig.suptitle("ARCANA R43-S — Variable historical fidelity and exact restart anchors")
    fig.savefig(work/"storage_policy.png",dpi=180,metadata={"Software":"ARCANA R43-S"})
if __name__=="__main__":main(Path(sys.argv[1]))
