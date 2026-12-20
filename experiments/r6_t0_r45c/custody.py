"""Audit only. No deletion. Run from scientific worktree with W set."""
from pathlib import Path
import os,json,csv,hashlib,sys,concurrent.futures as cf,subprocess
base=Path.cwd().parent
W=Path(os.environ['W'])
roots=sorted(p.parent for p in base.glob('ARCANA_R6_T0_R4*_NEW01/fair-pack.json'))
assert len(roots)==6
def sha(p):
 with open(p,'rb') as f:
  h=hashlib.sha256()
  while b:=f.read(4194304):h.update(b)
  return h.hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,x): (W/p).write_text(json.dumps(x,indent=2))
def verify(d):
 pack=read(d/'fair-pack.json')
 a=d/Path(pack['path']).name
 assert sha(a)==pack['sha256']
 inv=read(d/'fair-inventory.json')[0]
 keep=d/'fair-fresh-restore'/inv['root']
 paths=[keep,d/'fair-stage'/inv['root']]
 if (d/'.r45c-stage').exists():paths[1]=d/'.r45c-stage'/inv['root']
 files=read(keep/'MANIFEST.json')['files']|{'MANIFEST.json':inv['manifest_sha256']}
 for root in paths:
  assert {str(p.relative_to(root)) for p in root.rglob('*') if not p.is_dir()}==set(files),root
  for rel,h in files.items():
   p=root/rel
   assert not p.is_symlink() and p.resolve().is_relative_to(root) and sha(p)==h,p
 assert list(paths[1].parent.iterdir())==[paths[1]]
 print(d.name,len(files),'PASS',flush=True)
 return dict(path=str(d/'fair-stage'),survivor=str(keep),archive=str(a),archive_sha256=pack['sha256'],manifest=inv['manifest_sha256'],files=len(files),proof='all SHA256 and exact paths',consumers='one-shot pack only',action='quarantine then release if tests pass',authority='DUPLICATE_VERIFIED',recovery=f'mkdir {d}/fair-stage && tar --zstd -xf {a} -C {d}/fair-stage')
def scan(tag):
 seen=set();total=0;summary={}
 with (W/(tag+'.csv')).open('x') as out:
  c=csv.writer(out);c.writerow('path category device inode bytes allocated unique_allocated links owner source ref readers reconstructibility retention action estimated_release risk'.split())
  for d in roots+sorted(base.glob('ARCANA_Viewer_R4*'))+[Path.cwd()]:
   for rt,dirs,fs in os.walk(d):
    for p in [Path(rt)]+[Path(rt)/f for f in fs+dirs if (Path(rt)/f).is_symlink() or f in fs]:
     s=p.lstat();k=(s.st_dev,s.st_ino);n=s.st_blocks*512;u=0 if k in seen else n;seen.add(k);total+=u
     cat=next(iter(p.relative_to(d).parts),'root');dup=cat=='fair-stage'
     key=d.name+'/'+cat;summary[key]=summary.get(key,0)+u
     cls='RELEASE_AFTER_RESTORE_PROOF' if dup else 'KEEP_RUNTIME' if cat in ('work','fair-fresh-restore') or 'Viewer' in d.name else 'KEEP_AUTHORITY' if 'fair.tar' in cat else 'REVIEW_UNKNOWN'
     c.writerow([p,cat,*k,s.st_size,n,u,s.st_nlink,s.st_uid,d.name,'2e5e6344' if d==Path.cwd() else 'local','pack' if dup else 'see graph','manifest' if dup else 'protected',cls,'review' if dup else 'keep',n if dup and s.st_nlink==1 else 0,'conditional' if dup else 'protected'])
 write(tag+'.json',dict(total=total,allocation=dict(sorted(summary.items(),key=lambda x:-x[1]))))
if __name__=='__main__':
 scan(sys.argv[1])
 if len(sys.argv)>2:
  with cf.ThreadPoolExecutor(5) as pool:write('cleanup_plan.json',list(pool.map(verify,roots)))
