"""Path DP baseline and exact shared-payload MILP on observed windows."""
from materialize import *
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import lil_matrix
import collections
def lines(name):return list(map(json.loads,(W/(name+'.jsonl')).read_text().splitlines()))
mandatory={0,1,3,4,24,25,41,42,43}
def closure():
 a=History(FILE,False,read(W/'cas.json')['mesh'])
 keys={r[0]:r[1:] for r in a.sql.execute('select id,parent,length(payload),depth from objects')}
 masks=collections.defaultdict(int);heads=[]
 for i,pin in enumerate(read(W/'cas.json')['pins']):
  f=a.frame(i,checkpoint(i),pin);heads.append(a.sql.execute('select length(header) from frames where i=?',(i,)).fetchone()[0])
  for layer in f.values():
   for _,_,refs in layer.values():
    for k in refs:
     for step in range(9):
      masks[k]|=1<<i;k=keys[k][0]
      if k is None:break
     else:raise ValueError('depth')
 assert len(masks)==len(keys)
 weights=collections.Counter()
 for k,mask in masks.items():weights[mask]+=keys[k][1]
 for i,v in enumerate(heads):weights[1<<i]+=v
 margin=FILE.stat().st_blocks*512-sum(weights.values());assert margin>0
 save('closures.json',dict(groups=sorted(weights.items()),index_upper=margin,header=heads,depth=collections.Counter(k[-1] for k in keys.values()),fanout=max(collections.Counter(v[0] for v in keys.values() if v[0]).values(),default=0)))
 a.sql.close()
def planning():
 costs=read(W/'closures.json')
 groups=costs['groups'];fixed=costs['index_upper']+sum((W/x).stat().st_size for x in ('catalog.json','events.zst','segment.json','oracle.jsonl','cas.json','abi_manifest.json'))
 d=[0]+[max(x['wall'] for m in MODES for tag in ('raw','numeric') for x in lines(tag+'-'+m) if x['i']==i) for i in range(1,44)]
 io=max(x['t'] for x in lines('global'))+max(x['setup'] for m in MODES for x in lines('raw-'+m))
 return dict(groups=groups,fixed=fixed,steps=d,io=io,margin=1.25,mandatory=sorted(mandatory))
def solve(inp,sla):
 mandatory=set(inp['mandatory']);nodes=list(range(len(inp['steps'])));last=nodes[-1]
 groups=inp['groups'];fixed=inp['fixed']
 def cost(path):
  mask=sum(1<<j for j in path)
  return fixed+sum(v for b,v in groups if b&mask)
 def latency(i,k):return inp['margin']*(inp['io']+sum(inp['steps'][i+1:k+1]))
 edges={(i,j):max(latency(i,k) for k in range(i,j)) for i in nodes for j in nodes if i<j and not mandatory.intersection(range(i+1,j))}
 edges={e:v for e,v in edges.items() if v<=sla}
 def describe(p):
  delays=[latency(max(i for i in p if i<=k),k) for k in nodes]
  assert max(delays)<=sla and mandatory<=set(p)
  return dict(anchors=p,bytes=cost(p),max_s=max(delays),mean_s=sum(delays)/len(delays),event_mean_s=float(np.average(delays,weights=[1+len(r['events']) for r in R['accepted']])))
 dp={0:(0,[0])}
 for j in nodes[1:]:
  dp[j]=min((dp[i][0]+cost([j])-fixed,dp[i][1]+[j]) for i in nodes[:j] if (i,j) in edges)
 greedy=[0]
 while greedy[-1]!=last:greedy.append(max(j for i,j in edges if i==greedy[-1]))
 uni=[]
 for n in range(1,last+1):
  p=sorted(mandatory|set(nodes[::n]))
  if all(e in edges for e in zip(p,p[1:])):uni.append(describe(p))
 # Each infeasible interval requires a pivot. y edges implement equivalent single path flow.
 t=time.monotonic();n=len(nodes);k=n+len(edges);length=k+len(groups)
 count=2*n+sum(b.bit_count() for b,v in groups)
 A=lil_matrix((count,length));lo=np.full(count,-np.inf);hi=np.zeros(count)
 for j in nodes:
  A[j,j]=-1;A[n+j,j]=-1;lo[j]=lo[n+j]=0
 lo[0]=hi[0]=lo[n+last]=hi[n+last]=-1
 for v,(i,j) in enumerate(edges,n):A[j,v]=1;A[n+i,v]=1
 c=np.zeros(length);lb=np.zeros(length);lb[list(mandatory)]=1
 row=2*n
 for v,(b,value) in enumerate(groups,k):
  c[v]=value/1e6
  for i in nodes:
   if b&(1<<i):A[row,i]=1;A[row,v]=-1;row+=1
 sol=milp(c,integrality=np.ones(length),bounds=Bounds(lb,1),constraints=LinearConstraint(A.tocsr(),lo,hi),options={'mip_rel_gap':0.,'time_limit':90})
 assert sol.success
 best=describe([i for i in nodes if sol.x[i]>.5]);assert abs(best['bytes']-fixed-sol.fun*1e6)<1
 return dict(sla=sla,uniform=min(uni,key=lambda r:r['bytes']),greedy=describe(greedy),dp=describe(dp[last][1]),milp=best,gap=sol.mip_gap,elapsed=time.monotonic()-t)
if __name__=='__main__':
 if sys.argv[1]=='closure':closure()
 else:
  inp=planning();save('optimizer_inputs.json',inp);save('pareto.json',[solve(inp,s) for s in (900,3600,14400,43200,86400)])
