"""Bound the isolated single-process multithread campaign; sample all memory and disk."""
from pathlib import Path
import json
import os
import resource
import signal
import subprocess
import sys
import time

def main(work,code):
    root=work/"physical_campaign"
    log=work/"physical_campaign_v2.log"
    started=time.monotonic()
    max_rss=max_pss=max_disk=0;reason="COMPLETED"
    with log.open("x") as stream,(work/"resource_samples_v2.jsonl").open("x") as samples:
        proc=subprocess.Popen([sys.executable,str(code),str(root),str(work)],stdout=stream,stderr=subprocess.STDOUT,start_new_session=True)
        while proc.poll() is None:
            try:
                status=Path(f"/proc/{proc.pid}/status").read_text()
                rss=int(next(line.split()[1] for line in status.splitlines() if line.startswith("VmRSS:")))*1024
                pss=int(next(line.split()[1] for line in Path(f"/proc/{proc.pid}/smaps_rollup").read_text().splitlines() if line.startswith("Pss:")))*1024
            except (FileNotFoundError,ProcessLookupError,StopIteration):rss=pss=0
            disk=sum(p.stat().st_size for p in work.rglob("*") if p.is_file())
            max_rss=max(rss,max_rss);max_pss=max(pss,max_pss);max_disk=max(disk,max_disk)
            elapsed=time.monotonic()-started
            samples.write(json.dumps({"elapsed_s":elapsed,"aggregate_RSS_bytes":rss,"aggregate_PSS_bytes":pss,"campaign_disk_bytes":disk})+"\n");samples.flush()
            if max(rss,pss)>400_000_000_000 or disk>400_000_000_000 or elapsed>13800:
                reason="SAFETY_LIMIT"
                os.killpg(proc.pid,signal.SIGTERM)
                try:proc.wait(timeout=60)
                except subprocess.TimeoutExpired:os.killpg(proc.pid,signal.SIGKILL);proc.wait()
                break
            time.sleep(1)
        rc=proc.wait()
    (work/"resource_summary_v2.json").write_text(json.dumps({"exit_code":rc,"reason":reason,"elapsed_wall_s":time.monotonic()-started,
        "peak_aggregate_RSS_bytes":max_rss,"peak_aggregate_PSS_bytes":max_pss,"peak_campaign_disk_bytes":max_disk,
        "hard_RAM_bytes":500_000_000_000,"hard_disk_bytes":500_000_000_000,"hard_wall_s":14400,
        "threads_in_single_process_no_MPI_or_GPU":True},indent=2)+"\n")
    sys.exit(rc)
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
