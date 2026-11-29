"""Bounded primary source acquisition; unreviewed rights stay in private quarantine."""
import json,time,urllib.request
from common import *
BASE=EV.parents[1];PRIVATE=BASE/'ARCANA_P1R2_PRIVATE_SOURCES_20261129_NEW01'
def fetch(url,name,public=False):
 root=ROOTS['A'];log=root/'ACQUISITIONS.jsonl';rows=[json.loads(x) for x in log.read_text().splitlines()] if log.exists() else [];assert len(rows)<48;assert sum(r.get('bytes',0) for r in rows)<536870912
 folder=root/'sources' if public else PRIVATE;folder.mkdir(parents=True,exist_ok=True);target=folder/name;assert not target.exists();row={'url':url,'name':name,'public':public,'status':'FAILED','started_s':time.time()}
 try:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'ARCANA-research-source-audit'}),timeout=40) as response:
   data=response.read(67108865);assert len(data)<=67108864;target.write_bytes(data);row.update(status='ACQUIRED_LICENSE_PENDING' if not public else 'ACQUIRED',bytes=len(data),sha256=sha(target),path=str(target),final_url=response.url)
 except Exception as e:row['error']=repr(e)
 with log.open('a') as f:f.write(json.dumps(row)+'\n')
 print(row,flush=True);return target if row['status']!='FAILED' else None
if __name__=='__main__':
 import sys
 fetch(sys.argv[1],sys.argv[2],len(sys.argv)>3 and sys.argv[3]=='public')
