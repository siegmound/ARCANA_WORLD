"""Read-only, one-device, non-following inventory."""
import csv,os,json,sys,stat,subprocess,hashlib,time,gzip
from pathlib import Path
from collections import Counter
W=Path(os.environ['W']).resolve()
BASE=Path.cwd().parent
def put(name,x): (W/name).write_text(json.dumps(x,indent=2))
def read(p):return json.loads(Path(p).read_bytes())
def git(p,*args):return subprocess.check_output(['git','-C',str(p),*args],text=True).strip()
def campaign(name):
 return name.startswith(('ARCANA_R6_T0_R40_','ARCANA_R6_T0_R41_','ARCANA_R6_T0_R42_','ARCANA_R6_T0_R43S_','ARCANA_R6_T0_R44_','ARCANA_Viewer_R4','ARCANA_WORLD_R44_DEV','ARCANA_WORLD_R46H_DEV','ARCANA_R45C','ARCANA_R46H'))
def processes():
 out={}
 for p in Path('/proc').glob('[0-9]*'):
  try:
   if p.stat().st_uid!=os.getuid():continue
   files=[]
   for f in [p/'cwd',*list((p/'fd').iterdir())]:
    try:t=os.readlink(f)
    except OSError:continue
    if t.startswith(str(BASE)+'/'):files.append(t)
   if files:out[p.name]=dict(command=(p/'comm').read_text().strip(),paths=files)
  except OSError:pass
 return out
def scan(tag):
 dev=BASE.stat().st_dev;seen=set();rows=[];links={};repos=[];mounts=[]
 with gzip.open(W/(tag+'_paths.csv.gz'),'xt',compresslevel=1) as f:
  c=csv.writer(f);c.writerow('path dev ino bytes blocks512 links mtime_ns mode'.split())
  for d in sorted(BASE.iterdir(),key=lambda d:(not campaign(d.name),d.name)):
   total=Counter()
   def visit(p):
    try:s=p.lstat()
    except OSError as e:mounts.append([str(p),str(e)]);return
    if s.st_dev!=dev:mounts.append(str(p));return
    if p.name=='.git':repos.append(str(p.parent))
    inode=(s.st_dev,s.st_ino);alloc=s.st_blocks*512
    total.update(dict(logical=s.st_size,allocated=alloc,unique=0 if inode in seen else alloc,count=1))
    seen.add(inode)
    if stat.S_ISLNK(s.st_mode):
     total['symlinks']+=1
     if d.name not in ['ARCANA_R46H']:links[str(p)]=os.path.normpath(os.path.join(p.parent,os.readlink(p)))
    if s.st_nlink>1 and stat.S_ISREG(s.st_mode):total['hardlinks']+=1
    c.writerow([p.relative_to(BASE),*inode,s.st_size,s.st_blocks,s.st_nlink,s.st_mtime_ns,s.st_mode])
    if stat.S_ISDIR(s.st_mode):
     for x in p.iterdir():visit(x)
   visit(d)
   cls='KEEP_AUTHORITY' if 'EVIDENCE' in d.name or 'DELIVERY' in d.name else 'KEEP_RUNTIME' if campaign(d.name) or 'GEOMETRY_R1' in d.name else 'REVIEW_UNKNOWN'
   rows.append([d.name,int(campaign(d.name)),cls,*[total[k] for k in ('count','logical','allocated','unique','symlinks','hardlinks')]])
 rows.sort(key=lambda x:-x[6])
 with (W/(tag+'.csv')).open('x') as out:
  c=csv.writer(out);c.writerow('root campaign disposition entries logical allocated unique symlinks hardlinks'.split());c.writerows(rows)
 put(tag+'.json',dict(allocated_unique=sum(x[6] for x in rows),campaign=sum(x[6] for x in rows if x[1]),roots=len(rows),mounts=mounts,git_roots=repos))
 put(tag+'_links.json',links)
if __name__=='__main__':
 put('processes-'+sys.argv[1]+'.json',processes())
 scan(sys.argv[1])
