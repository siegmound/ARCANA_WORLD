"""Sample aggregate campaign process consumption without recording commands or paths."""
from pathlib import Path
import json
import os
import signal
import sys
import time

def main(work):
    tag=str(work.resolve())
    start=time.monotonic();seen=False
    out=work/"aggregate_resource_samples.jsonl"
    peaks={"RSS":0,"PSS":0,"disk":0}
    samples=0
    with out.open("x") as stream:
        while True:
            rows=[]
            for item in Path("/proc").iterdir():
                if not item.name.isdigit():continue
                try:
                    pid=int(item.name)
                    if pid==os.getpid():continue
                    argv=(item/"cmdline").read_bytes().split(b"\0")
                    if not argv or not any(b"r6_t0_r40_continuation/" in v for v in argv[1:3]):continue
                    if not any(k in argv[1] for k in (b"campaign.py",b"replay_physical.py")):continue
                    if not any(tag.encode() in a or b"ARCANA_R6_T0_R40_CONTINUATION_NEW01/work" in a for a in argv):continue
                    stat=(item/"stat").read_text().rsplit(")",1)[1].split()
                    cpu=float(int(stat[11])+int(stat[12]))/os.sysconf("SC_CLK_TCK")
                    status=(item/"status").read_text()
                    rss=int(next(x.split()[1] for x in status.splitlines() if x.startswith("VmRSS:")))*1024
                    pss=int(next(x.split()[1] for x in (item/"smaps_rollup").read_text().splitlines() if x.startswith("Pss:")))*1024
                    rows.append((pid,cpu,rss,pss))
                except (FileNotFoundError,ProcessLookupError,PermissionError,StopIteration,IndexError):continue
            if rows:seen=True
            if seen and not rows:break
            disk=sum(p.stat().st_size for p in work.rglob("*") if p.is_file())
            rss=sum(r[2] for r in rows);pss=sum(r[3] for r in rows)
            peaks["RSS"]=max(peaks["RSS"],rss);peaks["PSS"]=max(peaks["PSS"],pss);peaks["disk"]=max(peaks["disk"],disk)
            stream.write(json.dumps({"elapsed_s":time.monotonic()-start,"process_count":len(rows),"CPU_seconds":sum(r[1] for r in rows),"RSS_bytes":rss,"PSS_bytes":pss,"disk_bytes":disk})+"\n");stream.flush();samples+=1
            if max(rss,pss,disk)>400_000_000_000:
                for row in rows:
                    try:os.kill(row[0],signal.SIGTERM)
                    except ProcessLookupError:pass
                break
            if time.monotonic()-start>14400:break
            time.sleep(2)
    (work/"aggregate_resource_summary.json").write_text(json.dumps({"sample_count":samples,"peaks_bytes":peaks,"elapsed_wall_s":time.monotonic()-start},indent=2)+"\n")
if __name__=="__main__":
    main(Path(sys.argv[1]))
