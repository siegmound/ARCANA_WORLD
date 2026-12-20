"""Equivalent full reads, one request = all three modes, new handles and repeated reads."""
from comparator import *
from verification_cache import CachedRestartWriter
def run():
 p=read(W/'cas.json');msrs=lines()
 oracle={(x['i'],x['mode']):x['fields'] for x in map(json.loads,(W/'oracle.jsonl').read_text().splitlines())}
 assert len(msrs)==44
 with (W/'parity.jsonl').open('x') as out:
  for i in [0,1,3,4,7,15,23,24,25,31,39,41,42,43]:
   cp=checkpoint(i)
   for kind in ['Morton','RAW']:
    t=time.monotonic();columns=FiniteColumns(R40/'phase_reference') if kind=='Morton' else None
    a=Pack(DEST) if columns else CachedRestartWriter(ROOT/'archive',cache_bytes=800000000)
    for rep in range(2):
     for m in MODES:
      if columns:
       ref=msrs[i]['refs'][m];s=read_state(a,ref,columns)
       e=a.read_field(ref,'restart_envelope')
      else:
       s=unpack(a,cp['checkpoint'],m);e=a.query(cp['checkpoint'],m,'restart_envelope')
      assert bits_state(s)==oracle[i,m] and json.loads(e.tobytes())['controller']['clock_s']==s['clock']
     print(json.dumps(dict(i=i,kind=kind,t=time.monotonic()-t,rep=rep)),file=out,flush=True)
     t=time.monotonic()
    a.close()
if __name__=='__main__':run()
