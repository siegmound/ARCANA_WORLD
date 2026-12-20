"""One reviewed batch. Python -O forbidden. No recursive force or cleanup glob."""
from inventory import *
import signal
assert __debug__
Q=BASE/'.arcana-r46h-quarantine'
HOME=W
batch=os.environ.get('BATCH','a')
assert batch in ('a','b','c')
W=HOME/('batch-'+batch)
def put(name,x):(W/name).write_text(json.dumps(x,indent=2))
def hashfile(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def snapshot(p,tree=False):
 h=hashlib.sha256();size=0;counts=Counter();expected={}
 for f in [p,*sorted(p.rglob('*'))]:
  s=f.lstat()
  if f.is_symlink() and (p.name.startswith("pytest") or p.parent==Q):
   h.update(os.readlink(f).encode());size+=s.st_blocks*512;continue
  if s.st_nlink>1 and stat.S_ISREG(s.st_mode):
   counts[s.st_ino]+=1;expected[s.st_ino]=s.st_nlink
   if counts[s.st_ino]>1:size-=s.st_blocks*512
  assert s.st_dev==BASE.stat().st_dev and not f.is_symlink() and (f.is_dir() or f.is_file()),f
  if not (tree and f==p/'.git'):h.update(str((f.relative_to(p),s.st_ino,s.st_size,s.st_mtime_ns,s.st_mode)).encode())
  size+=s.st_blocks*512
 assert counts==expected
 return h.hexdigest(),size
def clean(p,head):
 assert git(p,'rev-parse','HEAD')==head
 assert all(l.startswith('!! .pytest_cache/') for l in git(p,'--no-optional-locks','status','--porcelain','--ignored','--untracked-files=all').splitlines())
 assert git(p,'for-each-ref','--contains',head,'--format=%(refname)','refs/remotes/origin')
 assert not (p/'.gitmodules').exists()
def plan():
 rows=[];holds={};links=read(HOME/'custody_before_links.json')
 def add(r):
  p=Path(r['path']);tree='head' in r
  try:
   assert p.resolve()==p and p.is_relative_to(BASE) and len(p.relative_to(BASE).parts)>=(1 if tree else (2 if p.name.startswith("pytest") else 3))
   assert p.name not in ('guard-transfer','archive','history','regression','regressions') and not any(t==str(p) or t.startswith(str(p)+'/') for src,t in links.items() if not src.startswith(str(p)+"/"))
   if tree:clean(p,r['head'])
   sig,b=snapshot(p,tree)
   assert not any(p.is_relative_to(a['path']) or Path(a['path']).is_relative_to(p) for a in rows)
   rows.append(dict(r,signature=sig,allocated=b,quarantine=str(Q/str(len(rows))),policy='DELETE_TEMPORARY' if p.name.startswith('pytest') or p.name=='__pycache__' else 'DELETE_OBSOLETE' if tree else 'DELETE_SUPERSEDED',risk='recoverable; on-demand legacy path restore',campaign=campaign(p.relative_to(BASE).parts[0])))
  except AssertionError as e:holds[str(p)]=str(e) or 'reference, link, protected or overlap'
 for f in sorted(HOME.glob('proof-*.json')):
  if batch=='c':continue
  if (f.stem.split('-')[1] in ('27','28','29','30','41','42','43s','44','G47'))!=(batch=='b'):continue
  proof=read(f)
  for r in proof['plan']:add(r)
  old=HOME/f.name.replace('proof','old')
  if old.exists():
   for r in read(old):add(dict(r,pin=proof['pin']))
 if batch=='c':
  for r in read(HOME/'legacy.json'):add(r)
 if batch=='b':
  from fixtures import fixtures
  for r in fixtures():add(r)
 for key,t in read(HOME/'git_worktrees.json').items():
  p=Path(key)
  if batch=='a' and p.name.startswith('ARCANA_WORLD_R6_THERMO_') and 'detached' in t['registration']:
   add(dict(path=key,head=t['head'],source=t['gitdir'],recovery=f"git worktree add --detach {key} {t['head']}",reason='published detached verification checkout + generated pytest index'))
  else:holds[key]='linked/branch checkout or unknown content or active consumer'
 put('unresolved_holds.json',holds);put('recovery_map.json',{r['path']:r['recovery'] for r in rows})
 with (W/'cleanup_plan.jsonl').open('x') as out:
  for r in rows:print(json.dumps(r),file=out)
 print(len(rows),sum(r['allocated'] for r in rows),sum(r['allocated'] for r in rows if r['campaign']),hashfile(W/'cleanup_plan.jsonl'))
def guard(p,r):
 assert not any(Path(t).is_relative_to(p) for job in processes().values() for t in job['paths']),p
 assert snapshot(p,'head' in r)[0]==r['signature'],p
 if 'head' in r:clean(p,r['head'])
def move(p,q,r):
 assert not q.exists() and not q.is_symlink()
 if 'head' in r:git(Path.cwd(),'worktree','move',str(p),str(q))
 else:p.rename(q)
def isolate(rows):
 assert len((HOME/'view-before.log').read_text().splitlines())>=18 and (HOME/'replay-before.json').exists()
 Q.mkdir(mode=0o700,exist_ok=True);assert not Q.is_symlink() and not list(Q.iterdir())
 signal.signal(signal.SIGTERM,lambda *_:sys.exit(1))
 try:
  for r in rows:
   p=Path(r['path']);guard(p,r);move(p,Path(r['quarantine']),r)
  with (W/'isolated.log').open('x') as f:subprocess.run(['bash','experiments/r6_t0_r46h/check.sh','isolated'],check=True,stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,W=str(W)),timeout=11000)
  for k in ['events','replay']:
   a=read(HOME/f'{k}-before.json');b=read(W/f'{k}-isolated.json')
   print(k,a==b,flush=True)
  assert (HOME/'events-before.json').read_bytes()==(W/'events-isolated.json').read_bytes()
  def frames(tag):return [l for l in ((HOME if tag=='before' else W)/f'view-{tag}.log').read_text().splitlines() if l.startswith(('R43V ','R44_READY '))]
  assert len(frames('before'))==18 and frames('before')==frames('isolated')
  for k in ['verdict','checkpoint','clock_s','verified_new_branch_states','verified_raw_bytes','events','inherited_checkpoints','inherited_histories']:assert a[k]==b[k]
  put('isolated.pass',hashfile(W/'cleanup_plan.jsonl'))
 except BaseException:
  for r in reversed(rows):
   q=Path(r['quarantine'])
   if q.exists():move(q,Path(r['path']),r)
  raise
def release(rows):
 assert read(W/'isolated.pass')==hashfile(W/'cleanup_plan.jsonl')
 for r in rows:guard(Path(r['quarantine']),r)
 with (W/'cleanup_apply_receipt.jsonl').open('x') as out:
  for r in rows:
   q=Path(r['quarantine']);assert q.parent==Q and q.resolve()==q and q.name.isdecimal()
   guard(q,r)
   if 'head' in r:git(Path.cwd(),'worktree','remove',str(q))
   else:
    for f in sorted(q.rglob('*'),reverse=True):
     if not f.is_symlink() and f.is_dir():f.rmdir()
     else:f.unlink()
    q.rmdir()
   print(json.dumps(dict(path=r['path'],allocated=r['allocated'],campaign=r['campaign'],released=not q.exists())),file=out,flush=True)
 Q.rmdir()
if __name__=='__main__':
 if sys.argv[1]=='plan':W.mkdir();plan()
 else:
  file=W/'cleanup_plan.jsonl';assert hashfile(file)==sys.argv[2]
  {'isolate':isolate,'release':release}[sys.argv[1]]([json.loads(l) for l in file.read_text().splitlines()])
