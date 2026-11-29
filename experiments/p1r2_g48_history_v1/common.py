"""Bounded isolated campaign utilities. Never writes a parent or canonical state."""
import json,hashlib,os,sys,time,resource
from pathlib import Path
CODE=Path(__file__).parent;CON=json.loads((CODE/'execution_contract.json').read_text());ROOTS={k:Path(v) for k,v in CON['roots'].items()};EV=ROOTS['A'].parent;OLD=EV/'R6_T0_P1B_RADIAL_REFERENCE_20261129_NEW01'
sys.dont_write_bytecode=True
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb') as f:
  for b in iter(lambda:f.read(2**20),b''):h.update(b)
 return h.hexdigest()
def plain(o):
 if hasattr(o,'item'):return o.item()
 if isinstance(o,Path):return str(o)
 raise TypeError(type(o).__name__)
def write(p,d):
 p=Path(p);assert not any((r/'MANIFEST.json').exists() and (p==r or r in p.parents) for r in ROOTS.values()),'SEALED_ROOT'
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('x') as f:json.dump(d,f,indent=2,sort_keys=True,default=plain);f.write('\n')
def bounded():
 resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
 for key in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:os.environ[key]='1'
class Budget:
 def __init__(self,lane,caps):
  self.path=ROOTS[lane]/'BUDGET.jsonl';self.caps=caps;self.used={k:0 for k in caps}
  if self.path.exists():
   for line in self.path.read_text().splitlines():
    d=json.loads(line);self.used[d['kind']]+=d['count']
 def reserve(self,kind,count=1,detail=None):
  if self.used[kind]+count>self.caps[kind]:raise RuntimeError('BUDGET_CAP_'+kind)
  self.used[kind]+=count
  with self.path.open('a') as f:f.write(json.dumps({'kind':kind,'count':count,'used':self.used[kind],'detail':detail,'unix_s':time.time()},default=plain)+'\n')
