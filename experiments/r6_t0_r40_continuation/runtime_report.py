"""Consolidate measured resource usage, source identities and replay disposition."""
from pathlib import Path
import json
import math
import platform
import statistics
import sys
import numpy
import scipy
from global_initialization import sha

def read(p):return json.loads(p.read_text())
def write(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+"\n")
def main(work):
    summaries=[read(work/n) for n in ("resource_summary.json","resource_summary_v2.json")]
    aggregate=read(work/"aggregate_resource_summary.json")
    samples=[json.loads(line) for line in (work/"aggregate_resource_samples.jsonl").read_text().splitlines()]
    cpu=[]
    for a,b in zip(samples,samples[1:]):
        if a["process_count"]==b["process_count"]==1 and b["CPU_seconds"]>=a["CPU_seconds"]:
            delta=b["elapsed_s"]-a["elapsed_s"]
            if delta>0:cpu.append((b["CPU_seconds"]-a["CPU_seconds"])/delta)
    r=read(work/"physical_campaign/result.json")
    resource={"execution_segments":summaries,"aggregate_watch":aggregate,
        "peak_aggregate_RAM_bytes":max(aggregate["peaks_bytes"]["RSS"],aggregate["peaks_bytes"]["PSS"],*(max(x["peak_aggregate_RSS_bytes"],x["peak_aggregate_PSS_bytes"]) for x in summaries)),
        "peak_sampled_disk_bytes":max(aggregate["peaks_bytes"]["disk"],*(x["peak_campaign_disk_bytes"] for x in summaries)),
        "sampled_mean_CPU_equivalents_when_one_process":statistics.mean(cpu),"sampled_peak_CPU_equivalents":max(cpu),
        "allocated_logical_CPUs":8,"GPU_invocations":0,"MPI_ranks":0,
        "mean_accepted_slab_trial_wall_s":statistics.mean(row["trial_wall_s"] for row in r["accepted"]),
        "mean_checkpoint_write_verify_read_wall_s":statistics.mean(row["checkpoint_wall_s"] for row in r["accepted"]),
        "accepted_slab_wall_s_sum":sum(row["trial_wall_s"]+row["checkpoint_wall_s"] for row in r["accepted"]),
        "rejected_trial_wall_s_sum":sum(row["wall_s"] for row in r["rejected"]),
        "payload_bytes_total":sum(ref["bytes"] for row in r["checkpoints"] for ref in row["payloads"].values()),
        "cpu_sampling_scope":"aggregate process CPU counter differences within stable one-process intervals; no machine-wide utilization inference"}
    write(work/"resource_report.json",resource)
    runtime={"Python":platform.python_version(),"numpy":numpy.__version__,"scipy":scipy.__version__,"architecture":platform.machine(),
        "CPU_model":next(line.split(":",1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")),
        "python_sha256":sha(Path(sys.executable)),"initial_contract_sha256":sha(work/"physical_campaign/contract.json"),
        "updated_contract_sha256":sha(work/"physical_campaign/contract_v2.json"),
        "operator_sources":{p.name:sha(p) for p in (Path(__file__).parent/"secular.py",Path(__file__).parent/"secular_updated.py",Path(__file__).parent/"geopotential.py",Path(__file__).parent/"membrane.py")},
        "parallel_strategy":"four independent branch/refinement jobs in one process, sparse Jacobi PCG with scaled sparse direct fallback, single-thread BLAS"}
    write(work/"runtime.json",runtime)
    replay={n:read(work/n) for n in ("replay_first_physical.json","replay_after_1y.json","replay_last_physical.json")}
    assert all(x["restart_vs_uninterrupted_exact"] for x in replay.values())
    write(work/"replay.json",replay)
    write(work/"authority.json",{"authorial_campaign":"R40 autonomous physical-model design and isolated global evolution authorization",
        "publication_authorized":True,"repository":"siegmound/ARCANA_WORLD","evidence_branch":"evidence/r6-t0-p1r40-continuation-20261218-new01",
        "FAIR_local_only":True,"hard_RAM_bytes":500_000_000_000,"hard_disk_bytes":500_000_000_000,"hard_execution_wall_s":14400,
        "canonical":False,"M01":False})
if __name__=="__main__":
    main(Path(sys.argv[1]))
