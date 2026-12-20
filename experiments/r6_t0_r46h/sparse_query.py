"""Offline verified query only. Input is a verified FAIR root and interval within R44."""
from pathlib import Path
import time,os,json,sys,resource
start=time.monotonic()
from hch import *
from migrate import R40,R42,F
from arcana_g47_archive import sha
from run_r41 import step_twice,MODES as factors
from run_r44 import validate_reports
from replay_msrs import bits_state
from native_return import install
from extended_kernel import load as extended
from zero_increment_endpoint import ZeroIncrementProjectedCentennial
import zero_increment_endpoint as ep
from pack import Pack
from migrate import load
from replay_window import clean
def read(p):return json.loads(p.read_bytes())
def schedule(root):
 s=read(root/'segment.json');b=(root/'events.zst').read_bytes()
 require(digest(b)==s['sha'] and 0<s['raw']<10**7)
 rows=verify(decode(b,s['raw'],1,'raw'),s['raw_sha'])
 require(rows[0]['pin']==read(root/'freeze.json') and s['catalog']==sha(root/'catalog.json'))
 return [r for r in rows if r['op']=='ACCEPT']
class Window:
 def __init__(self,root,mode,target):
  assert __debug__
  pin=read(root/'freeze.json');abi=read(root/'abi_manifest.json')
  require(sha(root/'abi_manifest.json')==pin['abi'] and sha(Path(sys.executable))==abi['python_binary'] and np.__version__==abi['numpy'])
  require(sha(root/'oracle.jsonl')==pin['oracle'] and sha(R42/'return_kernel.so')==abi['kernel'] and sha(F/'return_extended.so')==abi['extended'])
  self.steps=schedule(root);self.mode=mode
  require(0<=target<44 and len(self.steps)==44 and mode in MODES)
  self.oracle={r['i']:r for r in map(json.loads,(root/'oracle.jsonl').read_text().splitlines()) if r['mode']==mode}
  piv=read(root/'pivots.json')['indices']
  self.i=max(j for j in piv if j<=target);self.base=self.i
  self.cat=read(root/'catalog.json')[105:]
  self.model=ZeroIncrementProjectedCentennial(R40/'phase_reference',R40/'prestress_volume16')
  self.extended=False;self.orig=__import__('native_return').reference;install(R42/'return_kernel.so',8)
  a=Pack(root/'pivots')
  row=self.cat[self.i];key=a.domain_query(row['history'],row['branch'],mode,'geodynamics','SOURCE_global',0,row['clock_s'])['manifest']
  require(key==read_record(root,self.i,mode) and row['mesh_sha256']==self.model.m.columns.mesh.normalized_sha256)
  self.state=load(a,key,self.model.m.columns)
  require(digest(a.read_field(key,'restart_envelope').tobytes())==self.steps[self.i]['envelope_sha'])
  a.close();self.check()
 def check(self):
  r=self.oracle[self.i]
  require(self.state['clock'].hex()==r['clock']==self.cat[self.i]['clock_hex'] and r['checkpoint']==self.cat[self.i]['checkpoint'] and bits_state(self.state)==r['fields'])
 def query(self,target):
  require(self.i<=target<44 and target-self.base<=20)
  while self.i<target:
   j=self.i+1;step=self.steps[j];r=step['record'];dt=float.fromhex(step['dt_hex']);t=self.state['clock']
   require(dt>0 and dt==r['dt_s'] and t+dt/2+dt/2==self.cat[j]['clock_s']<=1047434469304.6006 and step['raw']['parent']==self.cat[self.i]['checkpoint'])
   if j>=4:
    require(r['operator_kind']=='STABLE_GPE_ZERO_INCREMENT_NATIVE_EXTENDED')
    if not self.extended:ep.reference=extended(F/'return_extended.so',8);self.extended=True
   else:
    require(r['operator_kind']=='STABLE_GPE_ZERO_INCREMENT_ENDPOINT');ep.reference=self.orig
   state,reports=step_twice(self.model,self.state,dt,factors[self.mode]);validate_reports(reports)
   require(clean(reports)==clean(r['branches'][self.mode]))
   self.state=state;self.i=j;self.check()
  self.check()
  return dict(authority='REPLAY_VERIFIED' if target!=self.base else 'NUMERIC_VIEW',checkpoint=self.cat[target]['checkpoint'],mode=self.mode,interval=[self.base,target],rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)
def read_record(root,i,m):
 return json.loads((root/'comparison.jsonl').read_text().splitlines()[i])['refs'][m]
if __name__=='__main__':
 root=Path(sys.argv[1]);target=int(sys.argv[2]);mode=sys.argv[3]
 w=Window(root,mode,target);setup=time.monotonic()-start
 for rep in range(2):
  t=time.monotonic();result=w.query(target)
  print('QUERY',json.dumps(dict(result,rep=rep,t=time.monotonic()-t,setup=setup)),flush=True)
