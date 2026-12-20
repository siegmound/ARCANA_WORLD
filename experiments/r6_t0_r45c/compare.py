"""Measure standalone dependency closures and an identical-block R44 encoder control."""
from migrate import *
from codec import encode
from collections import Counter
import csv
from pack import json_bytes
from concurrent.futures import ThreadPoolExecutor
from itertools import islice

def control(raw,width):
    return min(len(encode(raw,width,'raw',1)),len(encode(raw,width,'shuffle',6)))

def main():
    a=Pack(W/'msrs_v2')
    rows=[]
    with ThreadPoolExecutor(5) as pool:
        for i in SELECT:
            cp=R['checkpoints'][i]['checkpoint']
            refs=a.db.execute('select marker,sha from common where checkpoint=?',(cp,)).fetchone()
            assert digest(refs[0])==refs[1]
            sizes={};count=Counter();deps={};man=0
            for m,k in json.loads(refs[0]).items():
                man+=a.manifest_path(k).stat().st_size
                keys=set()
                for name,f in a.manifest(k).items():
                    keys.update(b['sha256'] for b in f['chunks'])
                    if 'layout' in f:keys.add(f['layout']['permutation_sha256'])
                direct=set(keys)
                for key in direct:
                    info=a.info(key)
                    if info['parent']:keys.add(info['parent'])
                deps[m]=dict(direct=len(direct),extra_blocks=len(keys-direct),standalone=sum(a.info(x)['packed_size'] for x in keys))
                for key in keys:sizes[key]=dict(a.info(key))
            t=time.monotonic();base=0
            it=iter(sizes.items())
            while batch:=list(islice(it,8)):
                jobs=[pool.submit(control,a.read_block(k),info['width']) for k,info in batch]
                base+=sum(j.result() for j in jobs)
            for s in sizes.values():count[s['codec']]+=s['packed_size']
            packed=sum(count.values())
            rows.append(dict(index=i,checkpoint=cp,control=base,packed=packed,codecs=count,
                             manifests=man,dependency=deps,shared_saved=sum(d['standalone'] for d in deps.values())-packed,
                             control_and_verify_s=time.monotonic()-t))
            print(i,base,packed,flush=True)
    a.close()
    (W/'standalone.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':main()
