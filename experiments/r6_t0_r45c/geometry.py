"""Audit whether *all* R44 materialized geometry is recoverable from the MSRS subset."""
from migrate import *
from msrs import compare
def main():
    writer=CachedRestartWriter(ROOT/'archive',cache_bytes=800000000)
    c=FiniteColumns(R40/'phase_reference')
    with (W/'geometry.jsonl').open('x') as out:
        for i,row in enumerate(R['checkpoints']):
            for mode in MODES:
                fields=writer.archive.manifest(row['manifests'][mode])
                data={k[4:]:writer.query(row['checkpoint'],mode,k) for k in fields if k.startswith('geo/')}
                data['chemical']=tuple(data.pop('chemical/'+str(j)) for j in range(4))
                original={'geo':data,'u':writer.query(row['checkpoint'],mode,'u')}
                matches=compare(original,reconstruct(minimal(original),c))
                print(json.dumps(dict(index=i,mode=mode,checkpoint=row['checkpoint'],
                         numeric_misses=[k for k,v in matches.items() if not v['numeric_bits']],
                         raw_misses=[k for k,v in matches.items() if not v['raw_bytes']])),file=out,flush=True)
            print(i,flush=True)
    writer.close()
if __name__=='__main__':main()
