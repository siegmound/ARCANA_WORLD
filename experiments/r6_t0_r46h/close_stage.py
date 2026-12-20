"""Release exact delivery staging copies and the scratch pivot pack only after restore."""
from inventory import W,read,processes
from arcana_g47_archive import sha,verify
import os,json
from pathlib import Path
def main():
 assert __debug__
 home=W.parent
 assert (home/'local-restore.log').read_text().endswith('PIVOTS_SCHEDULE_MILP 9\n')
 assert all((home/'cold-window'/(m+'.log')).read_text().count('QUERY ')==2 for m in ['nominal','lower_viscosity','upper_viscosity'])
 dirs=[]
 for k in ['fair','github']:
  rec=read(home/(k+'-receipt.json'));archive=home/f'r46h-{k}.tar.zst'
  assert sha(archive)==rec['archive_sha256']
  for name in ['stage','restore']:
   d=home/(k+'-'+name);p=d/rec['root']
   assert list(d.iterdir())==[p] and not any(x.is_symlink() for x in d.rglob('*'))
   assert verify(p)['manifest_sha256']==rec['manifest_sha256']
   dirs.append(d)
 piv=W/'pivots'
 assert {str(x.relative_to(piv)):sha(x) for x in piv.rglob('*') if x.is_file()}==read(W/'pivots.json')['files']
 dirs.append(piv)
 for p in dirs:
  assert p.resolve()==p and p.is_relative_to(home)
  assert not any(Path(f).is_relative_to(p) for t in processes().values() for f in t['paths'])
  for x in sorted(p.rglob('*'),reverse=True):
   if x.is_dir():x.rmdir()
   else:x.unlink()
  p.rmdir()
 print('STAGING_RELEASED_VERIFIED_ARCHIVES_RETAINED')
if __name__=='__main__':main()
