"""Generate R39 report tables and scientific scaling figure from measured data."""
import csv
import json
from pathlib import Path
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from projections import read

def main(work):
    s=read(work/"scaling.json");p=read(work/"projections.json");h=read(work/"history_scaling.json")
    rows=s["rows"]
    columns=("case","triangles","nodes","dof","nnz","csr_bytes","allocated_explicit_bytes","element_s","scatter_s","solve_s","matrix_free_s","solution_error","reference_element_error")
    with (work/"benchmark_table.csv").open("w") as f:
        writer=csv.DictWriter(f,fieldnames=columns);writer.writeheader()
        writer.writerows({k:r[k] for k in columns} for r in rows)
    projection=p["projections"]
    with (work/"projection_table.csv").open("w") as f:
        writer=csv.DictWriter(f,fieldnames=list(projection[0]));writer.writeheader();writer.writerows(projection)
    plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.grid":True,"grid.alpha":.2})
    fig,ax=plt.subplots(2,2,figsize=(11,8),layout="constrained")
    regional=[r for r in rows if r["case"].startswith("regional")]
    global_rows=[r for r in rows if r["case"].startswith("global")]
    for subset,marker,label in ((regional,"o","Regional SOURCE subsets"),(global_rows,"s","Global meshes")):
        x=[r["dof"] for r in subset]
        ax[0,0].loglog(x,[r["element_s"]+r["scatter_s"] for r in subset],marker=marker,label=label+" assembly")
        ax[0,0].loglog(x,[r["solve_s"] for r in subset],marker=marker,linestyle="--",label=label+" solve")
        ax[0,1].loglog(x,[r["csr_bytes"]/1e6 for r in subset],marker=marker,label=label)
    ax[0,0].set(xlabel="Tangential DOFs",ylabel="Wall time (s)",title="Spherical P1 computational scaling")
    ax[0,1].set(xlabel="Tangential DOFs",ylabel="CSR storage (MB)",title="Sparse matrix memory")
    a=[r for r in p["strong_scaling"] if r["case"]=="global_SOURCE"]
    ax[1,0].plot([r["workers"] for r in a],[r["speedup"] for r in a],marker="o",label="Full SOURCE assembly")
    ax[1,0].plot([r["workers"] for r in p["weak_scaling"]],[r["weak_efficiency"] for r in p["weak_scaling"]],marker="s",label="Weak scaling efficiency")
    ax[1,0].set(xlabel="CPU workers",ylabel="Relative speed / efficiency",title="Parallel scaling")
    for arm in h["content_addressed"]:
        ax[1,1].plot([r["checkpoints"] for r in arm["rows"]],[r["content_addressed_bytes"]/1e6 for r in arm["rows"]],marker="o",label=arm["pattern"]+" chunk changes")
    ax[1,1].plot([r["checkpoints"] for r in h["content_addressed"][0]["rows"]],[r["full_compressed_bytes"]/1e6 for r in h["content_addressed"][0]["rows"]],linestyle="--",label="Full compressed snapshots")
    ax[1,1].set(xlabel="Checkpoints",ylabel="Persistent bytes (MB)",title="Content-addressed history")
    for axis in ax.ravel():axis.legend(fontsize=8,loc="best")
    fig.suptitle("ARCANA R39 — measured manufactured computational benchmarks",fontsize=15)
    fig.savefig(work/"scaling_curves.png",dpi=180,metadata={"Software":"ARCANA R39"})
    plt.close(fig)
if __name__=="__main__":
    main(Path(sys.argv[1]))
