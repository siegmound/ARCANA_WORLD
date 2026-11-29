"""Prepare an isolated, source-preserving BurnMan runtime (no EOS evaluation)."""
import hashlib,json,shutil,zipfile
from pathlib import Path
from acquire import ROOT,sha
src=ROOT/'vendor/burnman-2.1';dst=ROOT/'runtime/burnman-2.1';deps=ROOT/'runtime/dependencies'
assert not dst.exists()
shutil.copytree(src,dst);deps.mkdir(parents=True)
for name,meta in [('sympy-1.14.0-py3-none-any.whl','sympy_pypi_metadata.json'),('mpmath-1.3.0-py3-none-any.whl','mpmath_pypi_metadata.json')]:
 p=ROOT/'sources'/name
 # Metadata name varies only in acquisition inventory; require an exact PyPI-published digest.
 records=[json.loads(x) for x in (ROOT/'ACQUISITIONS.jsonl').read_text().splitlines()]
 metadata=[ROOT/'sources'/r['name'] for r in records if 'pypi' in r['url'] and name.split('-')[0] in r['url']]
 assert any(any(f['filename']==name and f['digests']['sha256']==sha(p) for f in json.loads(m.read_text()).get('urls',[])) for m in metadata)
 with zipfile.ZipFile(p) as z:
  assert all('..' not in Path(n).parts and not Path(n).is_absolute() for n in z.namelist());z.extractall(deps)
patches=[]
for p in (dst/'burnman/eos').glob('*.py'):
 old=p.read_text();new=old.replace('    def jit(fn):\n        return fn','    def jit(*args, **kwargs):\n        if args and callable(args[0]):\n            return args[0]\n        return lambda fn: fn')
 if new!=old:
  p.write_text(new);patches.append({'path':str(p.relative_to(dst)),'old_sha256':hashlib.sha256(old.encode()).hexdigest(),'new_sha256':sha(p),'change':'optional numba identity decorator accepts keyword arguments; no numerical expression changed'})
info=deps/'burnman-2.1.dist-info';info.mkdir();(info/'METADATA').write_text('Metadata-Version: 2.1\nName: burnman\nVersion: 2.1\n')
(ROOT/'PROVIDER_PREPARATION.json').write_text(json.dumps({'source_commit':'8175d647be944656039f00d89c779b66a7c847f3','original_source_preserved':True,'patches':patches,'runtime':str(dst),'dependencies':str(deps),'global_environment_changed':False},indent=2))
print('PREPARED',len(patches))
