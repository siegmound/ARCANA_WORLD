from inventory import *
from arcana_g47_archive import sha
def old():
 for n in range(27,40):
  d=BASE/f'ARCANA_R6_T0_R{n}_DELIVERY_NEW01'
  if not d.exists():continue
  root=next((d/'fair-fresh-restore').iterdir())
  files=read(root/'MANIFEST.json')['files'];plans=[]
  def examine(p):
   if p.is_symlink() or not p.is_dir():return
   rel=p.relative_to(d/'work');src=root/rel
   if not src.is_dir():return
   rows=list(p.rglob('*'));names={str(x.relative_to(p)) for x in rows if x.is_file()}
   if names and not any(x.is_symlink() for x in rows) and names=={str(x.relative_to(src)) for x in src.rglob('*') if x.is_file()} and all(files.get(str(rel/x))==sha(p/x) for x in sorted(names)):
    plans.append(dict(path=str(p),source=str(src),files=len(names),recovery=f'cp -a -- {src} {p}',reason='exact old work duplicate'))
   elif len(rel.parts)<3:
    for x in p.iterdir():examine(x)
  for p in (d/'work').iterdir():examine(p)
  put(f'old-{n}.json',plans);print(n,len(plans),flush=True)
if __name__=='__main__':old()
