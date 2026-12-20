"""Fresh provider != flushed kernel cache. One integrity hash per delivered field."""
from provider_hch import *
from dataclasses import replace
import random,resource
def batch(seed):
 random.seed(seed)
 oracle={(x['i'],x['mode']):x['fields'] for x in map(json.loads,(W/'oracle.jsonl').read_text().splitlines())}
 p=Provider(FILE);cat=p.rows;p.close()
 with (W/'queries.jsonl').open('x') as out:
  for i in [0,1,3,4,24,25,41,42,43]+random.sample(range(12,41),9):
   m=MODES[i%3];r=cat[i+105]
   for case,name,block,idx in [('geo','geo/z',None,None),('block','stress',0,None),('column','stress',None,tuple(j*128880*3+12 for j in range(64))),('field','heat',None,None)]:
    q=request(r,m,name,idx)
    t=time.monotonic();p=Provider(FILE)
    for rep in range(3):
     a=p.query(q,'NUMERIC_EXACT',block)
     require(a['authority']=='NUMERIC_VIEW')
     v=a['values'];s=digest(numeric_bits(v));elapsed=time.monotonic()-t
     if idx is None and block is None:require(s==oracle[i,m][name])
     elif rep==0:
      w=CachedRestartWriter(ROOT/'archive')
      x=w.query(r['checkpoint'],m,name).reshape(-1);w.close()
      require(s==digest(numeric_bits(x[:v.size] if block is not None else x[list(idx)])))
     else:require(s==prev)
     print(json.dumps(dict(i=i,mode=m,case=case,rep=rep,t=elapsed,bytes=v.nbytes,cache=p.used,sha=s)),file=out,flush=True)
     prev=s;t=time.monotonic()
    p.close()
   print(i,flush=True)
 with (W/'global.jsonl').open('x') as out:
  for i in [0,1,3,4,7,15,23,24,25,31,39,41,42,43]:
   t=time.monotonic();p=Provider(FILE)
   for rep in range(2):
    f=p.db.frame(i,checkpoint(i),p.pins[i])
    for m in MODES:
     s=recover(p.db,f[m],p.columns);require(bits_state(s)==oracle[i,m])
     e=json.loads(p.db.field(f[m]['restart_envelope']).tobytes());require(e['controller']['clock_s']==s['clock'])
    print(json.dumps(dict(i=i,rep=rep,t=time.monotonic()-t,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)),file=out,flush=True)
    t=time.monotonic()
   p.close()
if __name__=='__main__':batch(46)
