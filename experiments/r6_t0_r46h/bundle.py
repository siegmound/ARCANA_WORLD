"""Private FAIR and explicit public allowlist. No credentials, native state or private paths in public extract."""
from inventory import W,put
from arcana_g47_archive import verify,pack,extract,sha
from pathlib import Path
import json,re,os
TAG='R6_T0_P1R46H_20261220_NEW01'
PUBLIC=Path(__file__).with_name('public.txt').read_text().splitlines()
def review():
 assert len(PUBLIC)==len(set(PUBLIC))==22
 for name in PUBLIC:
  target=W/name
  assert target.parent==W and not target.is_symlink() and target.is_file()
  s=target.read_text()
  assert not re.search(r'(/home/|/tmp/|file://|@|[Pp]assword|[Bb]earer |BEGIN .*PRIVATE|gh[pousr]_|github_pat_|[Aa]ccess_[Kk]ey|api[_-]?key|<script)',s),name
  print(name,len(s),sha(target),flush=True)
def selected():
 for p in sorted(W.rglob('*')):
  n=p.relative_to(W)
  if p.is_symlink() or not p.is_file():continue
  if len(n.parts)==1 or n.parts[0]=='pivots' or (len(n.parts)==2 and n.parts[0] in ('batch-a','batch-b','batch-c','rollback-a')):yield p
def bundle(kind):
 parent=W.parent;stage=parent/(kind+'-stage')/TAG;stage.mkdir(parents=True)
 files={}
 for p in (selected() if kind=='fair' else [W/k for k in PUBLIC]):
  rel=p.relative_to(W);dest=stage/rel;dest.parent.mkdir(exist_ok=True,parents=True)
  os.link(p,dest);files[str(rel)]=sha(p)
 assert not set(PUBLIC)-files.keys()
 (stage/'MANIFEST.json').write_text(json.dumps(dict(schema='R46H_EVIDENCE_V1',scope=kind,files=files),sort_keys=True,indent=2))
 rec=verify(stage);target=parent/f'r46h-{kind}.tar.zst';pack([stage],target)
 rec.update(archive_sha256=sha(target),archive_bytes=target.stat().st_size)
 (parent/f'{kind}-receipt.json').write_text(json.dumps(rec,indent=2))
 restored=extract(target,parent/(kind+'-restore'))
 assert len(restored)==1 and all(rec[k]==v for k,v in restored[0].items())
 print(kind,rec,flush=True)
if __name__=='__main__':
 review();bundle('github');bundle('fair')
