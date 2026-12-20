"""Earlier receipt dialects and regenerable, git-ignored module caches only."""
from inventory import *
from arcana_g47_archive import sha,verify
import importlib.util
def plan_legacy():
 rows=[]
 for n in (24,25,26):
  d=next(BASE.glob(f'ARCANA_R6_T0_R{n}_*'))
  rec=read(f'experiments/r6_t0_r{n}/receipt.json')
  pin=rec.get('fair',rec.get('fair_evidence'))
  a=d/f'r{n}-fair.tar.zst';p=d/'fair-stage'/pin['root'];src=d/('fair-restore' if n==24 else 'fair-local-restore')/pin['root']
  assert sha(a)==pin['archive_sha256']
  assert verify(p)==verify(src) and sha(p/'MANIFEST.json')==pin['manifest_sha256']
  assert not any(x.is_symlink() for x in p.rglob('*'))
  rows.append(dict(path=str(p),source=str(src),pin=pin,archive=str(a),reason='early receipt exact duplicate',recovery=f'cp -a -- {src} {p}'))
 for key,info in read(W/'git_worktrees.json').items():
  root=Path(key)
  if not root.is_dir() or root.name not in ['ARCANA_WORLD','ARCANA_WORLD_G36R2_DEV','ARCANA_WORLD_F2AV','ARCANA_WORLD_R6_PLATE58_VERIFY','ARCANA_WORLD_R6_GEOMETRY_R1_WORK']:continue
  tracked=set(git(root,'ls-files').splitlines())
  for p in root.rglob('__pycache__'):
   if p.is_symlink() or '.git' in p.parts:continue
   files=list(p.iterdir());sources={}
   for f in files:
    if f.is_symlink() or not f.is_file() or f.suffix!='.pyc' or f.read_bytes()[:4]!=importlib.util.MAGIC_NUMBER:break
    src=p.parent/(f.name.split('.cpython-312-pytest-')[0]+'.py') if '.cpython-312-pytest-' in f.name else Path(importlib.util.source_from_cache(str(f)))
    if not src.is_file() or src.is_symlink() or str(src.relative_to(root)) not in tracked or str(f.relative_to(root)) in tracked:break
    sources[str(src)]=sha(src)
   else:
    if files and subprocess.run(['git','-C',root,'check-ignore','-q',p]).returncode==0:
     rows.append(dict(path=str(p),source=str(p.parent),pin=sources,reason='ignored Python cache with tracked source',recovery='normal import with bytecode enabled, or compileall on pinned source files'))
 put('legacy.json',rows)
if __name__=='__main__':plan_legacy()
