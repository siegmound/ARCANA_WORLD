from migrate import *
from msrs import compare
def main():
 writer=CachedRestartWriter(ROOT/'archive',cache_bytes=800000000)
 c=FiniteColumns(R40/'phase_reference')
 exceptions=[]
 with (W/'oracle.jsonl').open('x') as out:
  for i,row in enumerate(R['checkpoints']):
   for mode in MODES:
    t=time.monotonic();state=unpack(writer,row['checkpoint'],mode)
    fields=bits_state(state)
    assert state['clock']==row['clock_s']
    original={'geo':state['geo'],'u':state['u']}
    misses=[k for k,v in compare(original,reconstruct(minimal(original),c)).items() if not v['numeric_bits']]
    if misses:exceptions.append([i,mode,misses])
    print(json.dumps(dict(i=i,mode=mode,fields=fields,checkpoint=row['checkpoint'],clock=state['clock'].hex(),wall=time.monotonic()-t)),file=out,flush=True)
 writer.close()
 assert [x[:2] for x in exceptions]==[[0,'nominal'],[41,'upper_viscosity']]
 (W/'exceptions.json').write_text(json.dumps(exceptions))
if __name__=='__main__':main()
