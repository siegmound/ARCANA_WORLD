"""Portable complete evidence archive, exact independent inventory verification."""
import argparse,hashlib,json,os,subprocess,tarfile
from pathlib import Path

def sha(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(2**20),b''):h.update(block)
 return h.hexdigest()

def verify(root):
 manifest=json.loads((root/'MANIFEST.json').read_text());inventory={str(f.relative_to(root)):sha(f) for f in sorted(root.rglob('*')) if f.is_file() and f!=root/'MANIFEST.json'}
 if inventory!=manifest['files']:raise RuntimeError('EXACT_EXTRACTED_INVENTORY:'+str(root))
 return {'root':root.name,'manifest_sha256':sha(root/'MANIFEST.json'),'files':len(inventory),'bytes':sum((root/n).stat().st_size for n in inventory),'exact_inventory_and_every_sha256':True}

def pack(roots,target):
 if target.exists():raise RuntimeError('ARCHIVE_EXISTS')
 roots=[r.resolve() for r in roots]
 with target.open('xb') as dest:
  z=subprocess.Popen(['/usr/bin/taskset','-c','0-7','/usr/bin/zstd','-T8','-3','-c'],stdin=subprocess.PIPE,stdout=dest)
  try:
   with tarfile.open(mode='w|',fileobj=z.stdin,dereference=False) as archive:
    for root in roots:
     verify(root)
     for path in [root,*sorted(root.rglob('*'))]:
      name=root.name if path==root else root.name+'/'+str(path.relative_to(root));info=archive.gettarinfo(str(path),arcname=name);info.uid=info.gid=0;info.uname=info.gname=''
      if path.is_symlink():
       if path.is_file():
        info.type=tarfile.REGTYPE;info.linkname='';info.size=path.stat().st_size
        with path.open('rb') as f:archive.addfile(info,f)
       elif path.is_dir():
        resolved=path.resolve(strict=True)
        if not any(resolved==r or r in resolved.parents for r in roots):raise RuntimeError('EXTERNAL_DIRECTORY_LINK:'+str(path))
        info.linkname=os.path.relpath(resolved,path.parent);archive.addfile(info)
       else:raise RuntimeError('BROKEN_OR_SPECIAL_LINK:'+str(path))
      elif path.is_file():
       with path.open('rb') as f:archive.addfile(info,f)
      elif path.is_dir():archive.addfile(info)
      else:raise RuntimeError('SPECIAL_EVIDENCE_FILE:'+str(path))
   z.stdin.close();rc=z.wait()
   if rc:raise RuntimeError('ZSTD_EXIT:'+str(rc))
  except BaseException:
   if z.poll() is None:z.terminate();z.wait()
   raise
 return {'path':str(target),'sha256':sha(target),'bytes':target.stat().st_size,'file_symlinks':'materialized, indexed content hashes preserved','directory_aliases':'relative portable links, not traversed or materialized'}

def extract(archive,destination):
 destination.mkdir(exist_ok=False);z=subprocess.Popen(['/usr/bin/zstd','-d','-c',str(archive)],stdout=subprocess.PIPE)
 try:
  with tarfile.open(fileobj=z.stdout,mode='r|') as t:t.extractall(destination,filter='data')
  z.stdout.close()
  if z.wait():raise RuntimeError('ZSTD_DECOMPRESS_EXIT')
 except BaseException:
  if z.poll() is None:z.terminate();z.wait()
  raise
 return [verify(root) for root in sorted(destination.iterdir()) if root.is_dir()]

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('action',choices=['pack','extract','verify']);p.add_argument('--root',type=Path,action='append');p.add_argument('--archive',type=Path);p.add_argument('--destination',type=Path);p.add_argument('--report',type=Path,required=True);a=p.parse_args()
 if a.report.exists():raise RuntimeError('REPORT_EXISTS')
 r=pack(a.root,a.archive) if a.action=='pack' else extract(a.archive,a.destination) if a.action=='extract' else [verify(r) for r in a.root]
 with a.report.open('x') as f:json.dump(r,f,indent=2);f.write('\n')
 print('ARCHIVE_ACTION_PASS',a.action,flush=True)
