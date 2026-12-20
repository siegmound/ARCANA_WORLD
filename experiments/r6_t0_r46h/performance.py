from consolidate import *
from horizon_budget import write_csv,run
from optimizer import planning,solve
import math
def measure(tag):
 end=read(W/f'{tag}-pass.json');assert end['last']==43
 traces={m:lines(tag+'-'+m) for m in MODES}
 for m,tr in traces.items():
  assert len(tr)==43 and all(x['i']==i and not x['misses'] and x['report_equal'] and x['checkpoint']==checkpoint(i)['checkpoint'] for i,x in enumerate(tr,1))
 cpu=sum(x['cpu'] for tr in traces.values() for x in tr)
 d=sum(x['dt_y'] for x in traces[MODES[0]])
 return dict(wall=end['wall'],year=d,cpu=cpu,rate=end['wall']/d,trace=traces)
def summarize():
 results={k:measure(k) for k in ('raw','numeric')};windows=[];matches=[]
 for k,r in results.items():
  tr=r.pop('trace')
  for n in (1,2,4,8,16,32,43):
   for j in range(44-n):
    wall=max(sum(x['wall'] for x in t[j:j+n]) for t in tr.values())
    cpu=sum(sum(x['cpu'] for x in t[j:j+n]) for t in tr.values())
    years=sum(x['dt_y'] for x in tr[MODES[0]][j:j+n]);events=sum(len(x['events']) for x in R['accepted'][j+1:j+n+1])
    windows.append(dict(kind=k,n=n,start=j,end=j+n,wall=wall,cpu=cpu,years=years,rate=wall/years,events=events))
  for j in [0,3,24,42]:
   base=read(W/f'control{j}-pass.json')['wall']
   hot=max(t[j]['wall'] for t in tr.values())
   matches.append(dict(kind=k,start=j,cold=base,reused=hot,ratio=base/hot))
  for name in ['solver','verify','model','setup','read']:
   r[name]=[sum(x[name] for x in tr[m]) for m in MODES]
 write_csv(W/'windows.csv',windows)
 assert all(r['identical'] for r in read(W/'controller.json'))
 mem=lines('resources')
 save('performance.json',dict(results=results,matches=matches,pss=max(x['pss'] for x in mem),rss=max(x['rss'] for x in mem),scratch=max(x['scratch'] for x in mem),observations=len(mem),full_branch_steps=258,bridge_steps=3,controller='44 accepted proposals from recorded refinement, rejected trials logged only',rejected_recomputed=False,physical_advances=0))
 inp=planning()
 # Include all measured full-load implementations in the conservative service bound.
 inp['io']=max(inp['io'],max(x['t'] for x in lines('parity'))+max(y['setup'] for m in MODES for y in lines('numeric-'+m)))
 costs=read(W/'reference_closures.json');old=read(W/'closures.json')
 inp['Morton']=dict(groups=costs['groups'],fixed=inp['fixed']-old['index_upper']+costs['index_upper'])
 save('optimizer_inputs.json',inp)
 pareto={}
 for kind in ['HCH','Morton']:
  z=inp if kind=='HCH' else inp|inp['Morton']
  pareto[kind]=[solve(z,s) for s in (900,3600,14400,43200,86400)]
 save('pareto.json',pareto)
 assert pareto['Morton'][2]['milp']['anchors']==read(W/'pivots.json')['indices']
 # Annual rates for three different measured workloads. The grouped suffix is the most relevant analogue.
 def rate(j,n):
  return max(x['rate'] for x in windows if x['start']==j and x['n']==n)
 rates=[max(sum(inp['steps'][26:])/sum(x['dt_s']/31557600 for x in R['accepted'][26:]),rate(27,16)),max(x['rate'] for x in windows if x['n']==43),max(x['rate'] for x in windows if x['n']==1)]
 old=read(BASE/'ARCANA_R45C/work/horizon_budget.json')
 log=max(old['log_B_y'],(read(W/'segment.json')['stored']+(W/'catalog.json').stat().st_size+(W/'oracle.jsonl').stat().st_size)/results['raw']['year'])
 A=max(sum(v for b,v in costs['groups'] if b & 1<<i) for i in range(44))+costs['index_upper']
 # Include working space for a full benchmark reconstruction and fallback triplet.
 cfg=dict(T=R['clock_s']/31557600,custody=read(W/'custody_clean.json')['campaign'],reserve=20_000_000_000,scratch=math.ceil(max(x['scratch'] for x in mem)/1e9)*10**9,setup=math.ceil(inp['io']*1.25),anchor=A,log=log,rates=[1.25*x for x in rates],observed_years=results['raw']['year'],baseline=old)
 save('budget_inputs.json',cfg);run(W/'budget_inputs.json',W)
if __name__=='__main__':summarize()
