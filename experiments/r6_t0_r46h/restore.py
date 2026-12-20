"""Public verification needs only Python. --native requires local FAIR and pinned runtime."""
from pathlib import Path
import hashlib,json,tempfile,sys
from horizon_budget import run
def sha(f):
 with f.open('rb') as src:return hashlib.file_digest(src,'sha256').hexdigest()
def verify(root,pin):
 assert __debug__ and sha(root/'MANIFEST.json')==pin
 manifest=json.loads((root/'MANIFEST.json').read_bytes());files=manifest['files']
 assert not any(x.is_symlink() for x in root.rglob('*'))
 assert set(files)=={str(f.relative_to(root)) for f in root.rglob('*') if f.is_file() and f!=root/'MANIFEST.json'}
 for n,h in files.items():assert sha(root/n)==h,n
 if manifest['scope']=='github':assert set(files)==set(Path(__file__).with_name('public.txt').read_text().splitlines())
 with tempfile.TemporaryDirectory() as d:
  run(root/'budget_inputs.json',Path(d))
  for k in ['budget_breakdown.csv','sensitivity.csv','pareto_capacity.csv','horizon_budget.json']:assert (Path(d)/k).read_bytes()==(root/k).read_bytes()
 print('EXACT_INVENTORY_BUDGET',len(files),pin,flush=True)
def native(root):
 from sparse_query import schedule
 from export_pivots import verify_pack
 def read(n):return json.loads((root/n).read_bytes())
 def lines(n):return list(map(json.loads,(root/n).read_text().splitlines()))
 assert len(schedule(root))==44 and len(read('catalog.json'))==149
 oracle={(x['i'],x['mode']):x['fields'] for x in lines('oracle.jsonl')};assert len(oracle)==132
 piv=read('pivots.json');verify_pack(root/'pivots',piv['indices'],oracle,lines('comparison.jsonl'))
 from optimizer import solve
 inp=read('optimizer_inputs.json')
 for kind,rows in read('pareto.json').items():
  for r in rows:
   result=solve(inp if kind=='HCH' else inp|inp['Morton'],r['sla'])
   assert result['milp']['bytes']==r['milp']['bytes'] and result['gap']==r['gap'] and result['gap']*result['milp']['bytes']<1
 print('PIVOTS_SCHEDULE_MILP',len(piv['indices']),flush=True)
if __name__=='__main__':
 root=Path(sys.argv[1]);verify(root,sys.argv[2])
 if '--native' in sys.argv:native(root)
