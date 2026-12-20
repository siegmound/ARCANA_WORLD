"""Read-only historical query service. Explicit archive adapters and fidelity."""
from materialize import *
from provider_r44 import HistoricalProvider,HistoricalRequest
from collections import OrderedDict
import io,subprocess
R41=next(BASE.glob('ARCANA_R6_T0_R41_DELIVERY_NEW01/fair-fresh-restore/*'))
class Provider:
 def __init__(self,path=None):
  meta=read(W/'segment.json');require(sha(W/'catalog.json')==meta['catalog'])
  self.rows=read(W/'catalog.json');self.lookup={r['clock_s']:i for i,r in enumerate(self.rows)}
  require(len(self.lookup)==149 and self.rows[-1]['checkpoint']==R['final_checkpoint'])
  self.cache=OrderedDict();self.used=0;self.cap=640_000_000;self.raw=None;self.db=None
  if path:
   p=read(W/'cas.json');self.db=History(path,False,p['mesh']);self.pins=p['pins']
   self.columns=FiniteColumns(R40/'phase_reference')
 def close(self):
  if self.db:self.db.sql.close()
  if self.raw:self.raw.close()
  self.cache.clear();self.used=0
 def old(self,r,m,name):
  ref=r['original_payloads'][m];root=(R40/'physical_campaign' if r['stage']=='R40' else R41/'campaign')/'payloads'
  p=root/ref['file'];require(p.resolve().parent==root and sha(p)==ref['sha256'])
  if p.suffix=='.zst':
   with subprocess.Popen(['zstd','-q','-d','-c',str(p)],stdout=subprocess.PIPE) as proc:
    b=proc.stdout.read(MAX+1);require(len(b)<=MAX and proc.wait()==0 and digest(b)==ref['raw_sha256'])
   p=io.BytesIO(b)
  with np.load(p,allow_pickle=False) as d:return d[name.replace('/','_')]
 def query(self,q,fidelity='RAW_EXACT',block=None):
  i=self.lookup.get(q.clock_s)
  if i is None or q.history_id!=R['history_id'] or q.branch_id!=R['branch_id'] or q.rheology_mode not in MODES or q.domain!='geodynamics' or q.support_id!='SOURCE_global' or q.resolution_level!=0 or fidelity not in ('RAW_EXACT','NUMERIC_EXACT') or block is not None and (fidelity!='NUMERIC_EXACT' or q.flattened_indices is not None):
   return dict(authority='UNKNOWN',reason='unsupported time, support, branch or fidelity')
  r=self.rows[i];m=q.rheology_mode;name=q.field
  key=(SCHEMA,r['abi'],r['mesh_sha256'],r['checkpoint'],m,name,block,fidelity)
  try:
   if key in self.cache:
    x,source=self.cache[key];self.cache.move_to_end(key)
   else:
    if fidelity=='NUMERIC_EXACT':
     if not self.db or i<105:return dict(authority='UNKNOWN',reason='numeric pilot coverage')
     j=i-105;f=self.db.frame(j,checkpoint(j),self.pins[j])[m];source='NUMERIC_VIEW'
     if name in f:x=self.db.field(f[name],block)
     elif name.startswith('geo/') and block is None:x=dict(flatten(recover(self.db,f,self.columns)))[name]
     else:raise KeyError(name)
    elif i<50:x=self.old(r,m,name);source='DECODED_RAW'
    else:
     if self.raw is None:self.raw=HistoricalProvider(ROOT/'archive',R43/'causal_archive')
     from dataclasses import replace
     y=self.raw.query(replace(q,flattened_indices=None))
     if y.get('authority')=='UNKNOWN':return y
     require(y['checkpoint']==r['checkpoint'] and not y.get('numerical_reconstruction'))
     x=y['values'];source='DECODED_RAW'
    x=np.asarray(x);x.setflags(write=False)
    while self.cache and self.used+x.nbytes>self.cap:self.used-=self.cache.popitem(last=False)[1][0].nbytes
    if 0<x.nbytes<=self.cap:self.cache[key]=(x,source);self.used+=x.nbytes
   if q.flattened_indices is not None:
    if len(q.flattened_indices)>1000000 or not all(type(k)==int and 0<=k<x.size for k in q.flattened_indices):raise IndexError
    x=x.ravel()[list(q.flattened_indices)]
   return dict(authority=source,values=x,checkpoint=r['checkpoint'],history_id=q.history_id,branch_id=q.branch_id,rheology_mode=m,field=name,clock_s=q.clock_s,abi=r['abi'],support=q.support_id,interval=None,source_anchor=r['checkpoint'])
  except (KeyError,IndexError):return dict(authority='UNKNOWN',reason='no field or range')
def request(r,m,field,idx=None):
 return HistoricalRequest(R['history_id'],R['branch_id'],m,r['clock_s'],field,idx)
def audit():
 p=Provider();rows=[]
 for i,r in enumerate(p.rows):
  m=MODES[i%3];t=time.monotonic();a=p.query(request(r,m,'clock'))
  require(float(a['values'])==r['clock_s'] and a['checkpoint']==r['checkpoint'])
  rows.append(dict(i=i,checkpoint=a['checkpoint'],mode=m,t=time.monotonic()-t))
  if not i%10:print(i,flush=True)
 from dataclasses import replace
 q=request(p.rows[-1],MODES[0],'clock')
 for field,x in [('clock_s',q.clock_s+1),('domain','ocean'),('resolution_level',1),('rheology_mode','wrong'),('branch_id','wrong'),('field','unavailable'),('flattened_indices',(-1,))]:
  require(p.query(replace(q,**{field:x}))['authority']=='UNKNOWN')
 p.close();save('provider.json',rows)
if __name__=='__main__':audit()
