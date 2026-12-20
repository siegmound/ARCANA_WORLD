from pathlib import Path
import os,json,time,subprocess
w=Path(os.environ['W'])
while not (w/'end.monitor').exists():
 rss=pss=0;pids=[]
 for p in Path('/proc').glob('[0-9]*'):
  try:
   if p.owner()!=Path.cwd().owner() or not (p/'cwd').resolve().is_relative_to(Path.cwd().parent):continue
   if (p/'comm').read_text().strip() not in ['python','python3','zstd','tar','git','git-lfs','pytest','timeout','bash']:continue
   mem={l.split(':')[0]:int(l.split()[1])*1024 for l in (p/'smaps_rollup').read_text().splitlines()[1:] if len(l.split())==3}
   rss+=mem['Rss'];pss+=mem['Pss'];pids.append(p.name)
  except (OSError,KeyError,ValueError):pass
 used=int(subprocess.check_output(['du','-sB1',w.parent]).split()[0])
 print(json.dumps(dict(t=time.time(),rss=rss,pss=pss,r45=used,pids=pids)),flush=True)
 if used>80000000000 or pss>400000000000:raise RuntimeError('reserve')
 time.sleep(10)
