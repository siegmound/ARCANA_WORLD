"""Generate disposable temporary and redundant public staging allowlist, without deleting."""
from custody import *
def items():
 for d in roots:
  a=read(d/'github-pack.json');archive=d/Path(a['path']).name
  assert sha(archive)==a['sha256']
  inv=read(d/'github-inventory.json')[0];keep=d/'github-remote-restore'/inv['root']
  files=read(keep/'MANIFEST.json')['files']|{'MANIFEST.json':inv['manifest_sha256']}
  for folder in ['github-remote-restore','github-fresh-restore','github-stage']:
   p=d/folder;root=p/inv['root']
   assert list(p.iterdir())==[root]
   assert {str(f.relative_to(root)) for f in root.rglob('*') if not f.is_dir()}==set(files)
   assert all(not (root/f).is_symlink() and sha(root/f)==h for f,h in files.items())
   if folder!='github-remote-restore':
    yield dict(path=str(p),archive=str(archive),archive_sha256=a['sha256'],manifest=inv['manifest_sha256'],survivor=str(keep),proof='every SHA256 and exact paths',consumers='completed GitHub restore',authority='DUPLICATE_VERIFIED',recovery=f'mkdir {p} && tar --zstd -xf {archive} -C {p}')
  for name in ['pytest-remote','pytest-local-restored','pytest-writer-remote','work/pytest','work/pytest-final','work/pytest-writer','work/pytest-writer-final']:
   p=d/name
   if not p.exists():continue
   assert all(x.name.startswith('test_') for x in p.iterdir())
   assert not any(name+'/' in f for f in read(next((d/'fair-fresh-restore').glob('*/MANIFEST.json')))['files'])
   cmd='python -m pytest -p no:cacheprovider tests/test_r44_restart_writer.py --basetemp' if 'writer' in name else 'bash ../ARCANA_R6_T0_R40_CONTINUATION_NEW01/work/regress.sh'
   yield dict(path=str(p),survivor='test sources and original logs',proof='pytest scratch only, excluded from FAIR',consumers='finished tests',authority='DELETE_TEMPORARY',recovery=f'{cmd} {p}')
 p=Path.cwd()/'experiments/r6_t0_r44/__pycache__'
 if p.is_dir() and all(x.suffix=='.pyc' and (p.parent/(x.name.split('.')[0]+'.py')).is_file() for x in p.iterdir()):
  yield dict(path=str(p),survivor=str(p.parent),proof='bytecode only, source present',consumers='disabled during tests',authority='REBUILDABLE_CACHE',recovery='python -m compileall experiments/r6_t0_r44')
def identity(p):
 entries={}
 for x in [p,*p.rglob('*')]:
  s=x.lstat();assert s.st_dev==p.stat().st_dev and not x.is_mount()
  entries[str(x.relative_to(p))]=[s.st_ino,s.st_size,s.st_mtime_ns,s.st_mode,s.st_blocks*512 if s.st_nlink==1 or x.is_dir() and not x.is_symlink() else 0]
 return entries
if __name__=='__main__':write('temporary_plan.json',list(items()))
