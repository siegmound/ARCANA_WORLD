import os,time,json,subprocess
from inventory import W,BASE
from pathlib import Path
while not (W/'end.monitor').exists():
    rss=pss=0;pids=[]
    for p in Path('/proc').glob('[0-9]*'):
        try:
            if p.stat().st_uid!=os.getuid() or not (p/'cwd').resolve().is_relative_to(BASE):continue
            mem={l.split(':')[0]:int(l.split()[1])*1024 for l in (p/'smaps_rollup').read_text().splitlines()[1:] if len(l.split())==3}
            rss+=mem['Rss'];pss+=mem['Pss'];pids.append(p.name)
        except (OSError,ValueError,KeyError):pass
    used=int(subprocess.check_output(['du','-sB1',W.parent]).split()[0])
    print(json.dumps(dict(t=time.time(),rss=rss,pss=pss,scratch=used,pids=pids)),flush=True)
    time.sleep(20)
