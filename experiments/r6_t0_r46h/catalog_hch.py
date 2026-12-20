"""Build exact reference catalog, immutable event segment and dependency contract."""
from migrate import *
from inventory import read,put
from hch import *
from arcana_g47_archive import sha
from run_r41 import ACCEPT
import csv
def make():
 pin=read(W/'freeze.json');cat=read(F/'catalog.json')
 assert pin['catalog']==sha(F/'catalog.json') and pin['schedule']==sha(ROOT/'result.json')
 for j,r in enumerate(cat):
  r.update(history=R['history_id'],branch=R['branch_id'],clock_hex=r['clock_s'].hex(),schema=SCHEMA,abi=pin['abi'] if j>=105 else 'ORIGINAL_STAGE_ONLY',scheme=(R['accepted'][j-105].get('operator_kind','PROJECTED') if j>=105 else r['stage']),fidelity='RAW_EXACT',raw_authority=r['stage']+'/FAIR')
 put('catalog.json',cat)
 rows=[dict(op='HEADER',pin=pin,conditions='P03 conditional, P09 eligibility only',transfer=read(ROOT/'transfer_result.json')['source_checkpoint'])]
 assert R['events'][0]['checkpoint']==cat[104]['checkpoint']
 rows.append(dict(op='ELIGIBILITY',event=R['events'][0],pre=cat[103]['checkpoint'],post=cat[104]['checkpoint'],inherited=True))
 writer=CachedRestartWriter(ROOT/'archive')
 checks=[]
 for i,(cp,r) in enumerate(zip(R['checkpoints'],R['accepted'],strict=True)):
  t=cat[i+104]['clock_s'];h=r['dt_s']/2
  assert t+h+h==r['clock_s']==cp['clock_s'] and cp['parent']==cat[i+104]['checkpoint']
  for rejection in R['rejected']:
   if rejection['clock_s']==t:rows.append(dict(op='REJECT',record=rejection,dt_hex=rejection['dt_s'].hex()))
  env=writer.query(cp['checkpoint'],'nominal','restart_envelope').tobytes()
  envelope=json.loads(env);controller=envelope['controller']
  assert controller['clock_s']==cp['clock_s'] and controller['accepted_steps']==i+1
  ratio=max(x[k+'_relative']/ACCEPT[k] for x in r['local_error'].values() for k in ['stress_increment','displacement_increment','geometry_area'])
  assert ratio<=1
  factor=.85/max(ratio,1e-9)**(1/3)
  proposal=min(1000*31557600,2*h*(max(.5,factor) if i>=4 else min(1.8,max(.85,factor))))
  checks.append(dict(index=i,ratio=ratio,proposed=proposal,actual=controller['next_dt_s'],identical=proposal==controller['next_dt_s']))
  rows.append(dict(op='ACCEPT',record=r,dt_hex=r['dt_s'].hex(),half_hex=h.hex(),clocks=[v.hex() for v in (t,t+h,t+h+h)],raw=cp,envelope_sha=digest(env),controller=controller,forcing=envelope['forcing']))
  for event in (e for e in R['events'] if e['checkpoint']==cp['checkpoint']):rows.append(dict(op='ELIGIBILITY',event=event,pre=cp['parent'],post=cp['checkpoint']))
 writer.close()
 assert sum(x['op']=='REJECT' for x in rows)==8 and sum(x['op']=='ELIGIBILITY' for x in rows)==163
 put('controller.json',checks)
 b=segment(rows);z=encode(b,1,'raw',6);assert verify(decode(z,len(b),1,'raw'),digest(b))==rows
 (W/'events.zst').write_bytes(z)
 put('segment.json',dict(raw=len(b),stored=len(z),raw_sha=digest(b),sha=digest(z),records=len(rows),catalog=sha(W/'catalog.json')))
 fields=list(csv.DictReader((BASE/'ARCANA_R45C/work/qualified_fields.csv').open()))
 assert len(fields)==3564
 oracle={(x['i'],x['mode']):x['fields'] for x in map(json.loads,(W/'oracle.jsonl').read_text().splitlines())}
 for f in fields:
  i=int(f['index']);m=f['mode'];name=f['field'];derive=name.startswith('geo/') and name not in ('geo/b','geo/mass','geo/sea') and (i,m) not in [(0,'nominal'),(41,'upper_viscosity')]
  f.update(restart_needed=not derive,domain='geodynamics',branch=R['branch_id'],fidelity='NUMERIC_EXACT',provider=SCHEMA,read_by='unpack / step_twice / vertical recovery / controller',written_by='restart_writer',generator='FiniteColumns via msrs.reconstruct' if derive else 'stored',parents=['geo/b','geo/mass','geo/sea','u','phase_reference'] if derive else ['raw manifest'],numeric_digest=oracle[i,m].get(name,'raw envelope manifest'))
 put('field_contract.json',dict(fields=fields,static=read(W/'dependency_graph.json'),exceptions=read(W/'exceptions.json'),policy='retain unless exact; no RNG',runtime=pin))
if __name__=='__main__':make()
