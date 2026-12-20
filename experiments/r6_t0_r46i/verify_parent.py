"""Stream verification without a second 3 GB extraction."""
import json,hashlib,tarfile,subprocess,sys
from pathlib import Path
def sha(f):return hashlib.file_digest(f,'sha256').hexdigest()
def verify(a,pin):
 with a.open('rb') as f:assert sha(f)==pin['archive_sha256']
 files={}
 with subprocess.Popen(['zstd','-qdc',a],stdout=subprocess.PIPE) as z:
  with tarfile.open(fileobj=z.stdout,mode='r|') as t:
   for item in t:
    if item.isdir():continue
    assert item.isfile()
    name=str(Path(item.name).relative_to(pin['root']))
    assert '..' not in Path(name).parts and name not in files
    f=t.extractfile(item)
    if name=='MANIFEST.json':
     b=f.read();assert hashlib.sha256(b).hexdigest()==pin['manifest_sha256'];expected=json.loads(b)['files']
    else:files[name]=sha(f)
  z.stdout.read();assert z.wait()==0
 assert files==expected and len(files)==pin['files']
 return files
if __name__=='__main__':
 assert __debug__
 root=Path(sys.argv[1]);out=Path(sys.argv[2])
 for k,pin in json.loads(Path('experiments/r6_t0_r46h/receipt.json').read_bytes())['archives'].items():
  files=verify(root/f'r46h-{k}.tar.zst',pin)
  for n in files:
   if (root/'work'/n).is_file():
    with (root/'work'/n).open('rb') as f:assert sha(f)==files[n],n
  (out/(k+'-verified.json')).write_text(json.dumps(files,sort_keys=True));print(k,len(files),flush=True)
