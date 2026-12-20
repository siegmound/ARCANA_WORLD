"""Reconcile private inventory and create redacted, comparable measurements."""
from optimizer import *
from inventory import BASE,processes
import csv
def stats(v):
 return dict(n=len(v),p50=float(np.median(v)),p95=float(np.percentile(v,95)),maximum=max(v))
def strip(x):
 if isinstance(x,dict):return {k:strip(v) for k,v in x.items() if k not in ('wall_s','elapsed_s')}
 if isinstance(x,list):return list(map(strip,x))
 return x
def frames(p):return [l for l in p.read_text().splitlines() if l.startswith(('R43V ','R44_READY '))]
def cleanup():
 a=read(W/'replay-before.json');v=frames(W/'view-before.log');assert len(v)==18
 paths=[];alloc=campaign=0;kinds=collections.Counter()
 for name in ['cleanup_plan','cleanup_apply_receipt']:
  with (W/(name+'.jsonl')).open('w') as f:
   for b in 'abc':
    root=W/('batch-'+b)
    assert sha(root/'cleanup_plan.jsonl')==read(root/'isolated.pass')
    for line in (root/(name+'.jsonl')).read_text().splitlines():
     x=json.loads(line);print(json.dumps(dict(batch=b,**x)),file=f)
 for batch in ['a','b','c','before','final']:
  d=W if len(batch)>1 else W/('batch-'+batch);tag=batch if d==W else 'isolated'
  assert strip(read(d/f'replay-{tag}.json'))==strip(a)
  assert read(d/f'events-{tag}.json')==read(W/'events-before.json')
  assert frames(d/f'view-{tag}.log')==v
  for k,n in [('writer',3),('format',4),('regression',156)]:assert f'{n} passed' in (d/f'{k}-{tag}.log').read_text()
 r=lines('cleanup_plan');released=lines('cleanup_apply_receipt')
 assert len(r)==len(released)==299
 for p,q in zip(r,released,strict=True):
  assert p['path']==q['path'] and p['allocated']==q['allocated'] and q['released'] and not Path(p['path']).exists()
  paths.append(p['path']);alloc+=p['allocated'];campaign+=p['allocated']*p['campaign'];kinds[p['reason']]+=1
 save('recovery_map.json',{p['path']:p['recovery'] for p in r})
 save('unresolved_holds.json',{k:x for b in 'abc' for k,x in read(W/f'batch-{b}/unresolved_holds.json').items() if k not in paths})
 save('test_summary.json',dict(before_and_after=True,quarantine_passes=3,rollbacks=1,reason='R34 regression job path protected',regression=156,writer=3,format=4,hch=9,frames=18,viewer_catalog=105,provider_catalog=len(read(W/'provider.json')),raw_states=a['verified_new_branch_states'],inherited=a['inherited_histories'],advances=0))
 save('cleanup_summary.json',dict(released=alloc,campaign_released=campaign,other_released=alloc-campaign,counts=kinds,prior=read(W/'custody_before.json')['campaign'],prior_tree=read(W/'custody_before.json')['allocated_unique'],ids={b:sha(W/f'batch-{b}/cleanup_plan.jsonl') for b in 'abc'},external_offload=0,active_lineages=1,active_producers=0))
def compression():
 s=read(W/'cas.json');p=read(W/'pivots.json');rows=lines('comparison')
 c=read(W/'reference_closures.json');old=sum(v for k,v in c['groups'])+c['index_upper']
 r=read(W/'closures.json')
 controls={str(i):read(W/f'control{i}-pass.json') for i in [-1,0,3,24,42]}
 save('controls.json',controls)
 q=lines('queries');g=lines('global');other=lines('parity')
 assert len(q)==216 and len(g)==28 and len(other)==56 and len(rows)==44
 summary={kind:{str(rep):stats([x['t'] for x in q if x['case']==kind and x['rep']==rep]) for rep in range(3)} for kind in ('field','block','geo','column')}
 for label,group in [('HCH',g),('Morton',[x for x in other if x['kind']=='Morton']),('RAW',[x for x in other if x['kind']=='RAW'])]:
  summary[label]={str(rep):stats([x['t'] for x in group if x['rep']==rep]) for rep in range(2)}
 save('query_stats.json',summary)
 metrics=dict(coverage=132,raw_logical=read(W/'replay-before.json')['verified_raw_bytes'],raw_first_packed=sum(int(x['first_packed']) for x in read(W/'field_contract.json')['fields']),raw_archive_allocated_with_starter=int(subprocess.check_output(['du','-sB1',ROOT/'archive']).split()[0]),hch=s['allocated'],hch_objects=s['objects'],depth=r['depth'],fanout=r['fanout'],hch_s=s['seconds'],morton=old,morton_s=sum(x['wall'] for x in rows),morton_objects=c['objects'],saving=1-s['allocated']/old,segment=read(W/'segment.json')['stored'],pivots=p['allocated'],pivots_indices=p['indices'])
 metrics['column_probe']=read(W/'information.json')
 save('compression.json',metrics)
 save('pivot_summary.json',dict(indices=p['indices'],bytes=p['allocated'],objects=p['objects'],max_interval=20,provenance='numeric, raw authority retained'))
 with (W/'fidelity_matrix.csv').open('w') as out:
  writer=csv.writer(out);writer.writerow(['fidelity','coverage','authority'])
  writer.writerows([['RAW_EXACT','132','R44 original'],['NUMERIC_EXACT','132','HCH and Morton pilots'],['CAUSAL_EXACT','see performance.json','schedule only'],['DERIVED_VIEW','18','viewer only']])
if __name__=='__main__':
 import subprocess
 cleanup()
 if len(sys.argv)>1:compression()
