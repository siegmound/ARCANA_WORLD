"""Generate derived tables, profile extracts and strong-scaling figures."""
from pathlib import Path
import csv
import json
import pstats
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root=Path(sys.argv[1])
counts=(1,2,4,8,16,32,64)
groups={
    "P1 states": ("P1","states"), "P1 P–T–X": ("P1","ptx"),
    "G48 48 cells": ("G48_full","mesh_48"),
    "History zlib": ("History","zlib6"), "History lzma": ("History","lzma3"),
}
tables={}
with (root/"scaling.csv").open("x") as handle:
    keys=["component","workers","seconds","items_per_second","speedup","efficiency",
          "summed_worker_peak_RSS_KiB","processes","parity"]
    writer=csv.DictWriter(handle,fieldnames=keys,extrasaction="ignore")
    writer.writeheader()
    for name,(directory,stem) in groups.items():
        tables[name]=[]
        for n in counts:
            file=root/directory/f"{stem}_{n}.json"
            if not file.exists():
                continue
            row=json.loads(file.read_text())
            if "parallel_parity" in row:
                row["parity"]=max(row["parallel_parity"].values())<=1e-10
            row.update(component=name,workers=n)
            tables[name].append(row)
            writer.writerow(row)

fig,axs=plt.subplots(2,2,figsize=(10,7),layout="constrained")
plots=(("seconds","Wall time (s)"),("speedup","Speedup"),("efficiency","Efficiency"),
       ("summed_worker_peak_RSS_KiB","Sum of worker peak RSS (GiB)"))
for ax,(key,label) in zip(axs.ravel(),plots):
    for name,rows in tables.items():
        passed=[r for r in rows if r.get("parity") and key in r]
        ax.plot([r["workers"] for r in passed],
                [r[key]/(2**20 if key.endswith("KiB") else 1) for r in passed],
                "o-",label=name)
    ax.set(xscale="log",yscale="log",ylabel=label,xlabel="Physical workers")
    ax.set_xticks(counts,labels=[str(n) for n in counts])
    ax.grid(alpha=.2)
axs[0,1].plot(counts,counts,":",color="gray",label="Ideal speedup")
axs[0,1].legend(fontsize=8)
fig.savefig(root/"strong_scaling.png",dpi=160)

with (root/"profile_summary.txt").open("x") as handle:
    for path in (root/"P1/kernels.prof",root/"G48/assembly.prof",
                 root/"History/zlib6.prof",root/"History/lzma3.prof"):
        if path.exists():
            print(path.relative_to(root),file=handle)
            stats=pstats.Stats(str(path),stream=handle).strip_dirs()
            stats.sort_stats("tottime").print_stats(20)
            stats.sort_stats("cumtime").print_stats(20)

for device in (0,1):
    with (root/f"GPU/device{device}.csv").open() as handle:
        rows=list(csv.DictReader(handle))
    for row in rows:
        row["gpu"]=device
        row["fp64_comparison_gate"]=(float(row["normalized_max_error"])<=1e-10 and
                                     float(row["conservation_max"])<=1e-10)
    path=root/f"GPU/gate_{device}.json"
    with path.open("x") as handle:
        json.dump(rows,handle,indent=2)
