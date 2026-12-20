"""Measure standalone FP80 value stream separately from its required raw-identity side stream."""
from migrate import *
from codec import encode,decode,digest
from pack import split,merge
from bench import csvout
from concurrent.futures import ThreadPoolExecutor

def measure(raw):
    t=time.monotonic()
    value,pad=split(raw,6)
    mid=time.monotonic()
    restored=decode(value,len(raw)//16*10,10,'shuffle')
    x=np.frombuffer(raw,'u1').reshape(-1,16)
    assert restored==x[:,:10].tobytes()
    assert merge((value,pad),len(raw))==raw
    return dict(raw=len(raw),values=len(value),padding=len(pad),encode_s=mid-t,verify_s=time.monotonic()-mid,
                numeric_sha=digest(restored),raw_sha=digest(raw))

def main():
    a=Pack(W/'msrs_v2')
    send=csvout('value_tier')
    with ThreadPoolExecutor(4) as pool:
        for i in SELECT:
            row=R['checkpoints'][i]
            for mode in MODES:
                k=a.domain_query(R['history_id'],R['branch_id'],mode,'geodynamics','SOURCE_global',0,row['clock_s'])['manifest']
                f=a.manifest(k)['stress']
                if f['dtype']!='<f16':continue
                for pos in range(0,len(f['chunks']),6):
                    jobs=[pool.submit(measure,a.read_block(b['sha256'])) for b in f['chunks'][pos:pos+6]]
                    for j,job in enumerate(jobs):send(dict(index=i,mode=mode,block=pos+j,**job.result()))
            send.file.flush()
            print(i,flush=True)
    send.file.close();a.close()
if __name__=='__main__':main()
