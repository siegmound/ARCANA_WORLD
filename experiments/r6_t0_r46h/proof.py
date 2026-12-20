from custody import sha, read, W, base
from pathlib import Path
import json,concurrent.futures as cf,os
def verify(d):
    stage=d.name.split('_T0_R')[1].split('_')[0].lower()
    if 'CONTINUATION' in d.name:stage+='_continuation'
    rec=Path('experiments/r6_t0_r'+stage+'/receipt.json')
    if not rec.exists():return
    pin=read(rec).get('archives',{}).get('fair') or read(rec).get('archive')
    if not pin or 'archive_sha256' not in pin:return
    root=d/'fair-fresh-restore'/pin['root']
    a=d/Path(read(d/'fair-pack.json')['path']).name
    assert sha(a)==pin['archive_sha256'] and sha(root/'MANIFEST.json')==pin['manifest_sha256']
    files=read(root/'MANIFEST.json')['files']|{'MANIFEST.json':pin['manifest_sha256']}
    def exact(p):
        return p.is_dir() and not p.is_symlink() and all(not x.is_symlink() for x in p.rglob('*')) and {str(x.relative_to(p)) for x in p.rglob('*') if x.is_file()}==set(files) and all(sha(p/x)==h for x,h in files.items())
    assert exact(root),root
    plan=[]
    def add(p,rel,rows):
        plan.append(dict(path=str(p),source=str(root/rel),archive=str(a),pin=pin,files=len(rows),recovery=f'cp -a -- {root/rel} {p}',reason='exact SHA256 duplicate'))
    if exact(d/('stage' if stage in ('35','36') else 'fair-stage')/pin['root']):add(d/('stage' if stage in ('35','36') else 'fair-stage')/pin['root'],'',files)
    if stage in ('40','40_continuation','41','42','43s','44'):
        for p in (d/'work').iterdir():
            if not p.is_dir() or p.is_symlink() or not (root/p.name).is_dir():continue
            entries=list(p.rglob('*'))
            if any(x.is_symlink() for x in entries):continue
            rows=[x for x in entries if x.is_file()]
            if rows and all(files.get(str(x.relative_to(d/'work')))==sha(x) for x in rows) and {str(x.relative_to(p)) for x in rows}=={str(x.relative_to(root/p.name)) for x in (root/p.name).rglob('*') if x.is_file()}:add(p,p.name,rows)
    (W/('proof-'+stage+'.json')).write_text(json.dumps(dict(pin=pin,plan=plan),indent=2))
    print('PASS',stage,len(files),len(plan),flush=True)
def audit(d):
    try:verify(d)
    except Exception as e:print('HOLD',d.name,repr(e),flush=True)
if __name__=='__main__':
    targets=sorted([p.parent for p in base.glob('ARCANA_R6_T0_R*/fair-pack.json')],reverse=True)
    with cf.ThreadPoolExecutor(5) as pool:list(pool.map(audit,targets))
