"""Bounded primary-source retrieval; retain bytes/errors, no global installation."""
import hashlib,json,urllib.request,urllib.error,time,os
from pathlib import Path
ROOT=Path(os.environ.get('ARCANA_P1B_EVIDENCE_ROOT','/home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1B_RADIAL_REFERENCE_20261129_NEW01')).resolve()
assert ROOT.name.startswith('R6_T0_P1B_RADIAL_REFERENCE_'), 'ISOLATED_EVIDENCE_ROOT_REQUIRED'
CON=json.loads((Path(__file__).with_name('execution_contract.json')).read_text())
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def fetch(url,name):
 assert not (ROOT/'MANIFEST.json').exists(),'SEALED_EVIDENCE_ROOT'
 folder=ROOT/'sources';folder.mkdir(exist_ok=True);journal=ROOT/'ACQUISITIONS.jsonl';records=[json.loads(x) for x in journal.read_text().splitlines()] if journal.exists() else [];assert len(records)<CON['resources']['max_download_requests'],'DOWNLOAD_REQUEST_CAP';assert not (folder/name).exists(),'WRITE_ONCE_SOURCE';assert sum(f.stat().st_size for f in folder.rglob('*') if f.is_file())<CON['resources']['max_total_download_bytes'],'TOTAL_DOWNLOAD_CAP'
 row={'request':len(records)+1,'url':url,'name':name,'status':'FAILED','started_unix_s':time.time()};target=folder/name
 try:
  request=urllib.request.Request(url,headers={'User-Agent':'ARCANA-P1B-scientific-source-audit','Accept':'application/json' if '/api/' in url or 'api.github.com' in url else '*/*'})
  with urllib.request.urlopen(request,timeout=60) as response:
   row.update(final_url=response.url,http_status=response.status,content_type=response.headers.get('Content-Type'),etag=response.headers.get('ETag'));declared=int(response.headers.get('Content-Length','0'));assert declared<=CON['resources']['max_download_bytes_each'],'INDIVIDUAL_DOWNLOAD_CAP';size=0
   with target.open('xb') as f:
    while True:
     block=response.read(2**20)
     if not block:break
     size+=len(block);assert size<=CON['resources']['max_download_bytes_each'],'STREAM_DOWNLOAD_CAP';f.write(block)
  row.update(status='ACQUIRED_UNREVIEWED_LICENSE',bytes=target.stat().st_size,sha256=sha(target))
 except Exception as e:row['error']=repr(e)
 with journal.open('a') as f:f.write(json.dumps(row,sort_keys=True)+'\n')
 print(row['request'],name,row['status'],row.get('bytes'),row.get('error'),flush=True)
 return row
if __name__=='__main__':
 import sys
 fetch(sys.argv[1],sys.argv[2])
