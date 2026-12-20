"""Frozen first 12 R44 times for training, 32 for testing. Byte-plane models only."""
from migrate import *
import csv,resource
from codec import encode,decode,xor
from codec_probe import block,manifest
from pack import split,merge
from causal_archive import CausalArchive
from collections import defaultdict

def csvout(name):
    f=(W/(name+'.csv')).open('x')
    def send(row):
        if not hasattr(send,'writer'):
            send.writer=csv.DictWriter(f,fieldnames=row.keys());send.writer.writeheader()
        send.writer.writerow(row)
    send.file=f
    return send

def planes(a):
    return np.array([np.bincount(x,minlength=256) for x in a.T])

def entropy(h):
    p=h/h.sum(axis=1,keepdims=True)
    return -(p*np.log2(np.maximum(p,1e-300))).sum(axis=1)

def mi(a,b):
    # Uniformly selected aligned byte pairs per byte plane. Plug-in MI has positive bias.
    total=0.
    for x,y in zip(a.T,b.T):
        h=np.bincount(x.astype('i4')*256+y,minlength=65536).reshape(256,256)
        p=h/len(x);ix=h>0
        total+=(p[ix]*np.log2(p[ix]/np.outer(p.sum(axis=1),p.sum(axis=0))[ix])).sum()
    return total

def sample(raw,w):
    # Same contiguous elements at three offsets. No dtype conversion of FP80.
    a=np.frombuffer(raw,'u1').reshape(-1,w)
    if len(a)>24576:
        a=np.concatenate((a[:8192],a[len(a)//2:len(a)//2+8192],a[-8192:]))
    return a.copy()

def profile(meta,a,pred,method,train,emit,codecs):
    n,w=a.shape
    x=np.bitwise_xor(a,pred) if pred is not None else a
    hist=planes(x)
    key=(meta['mode'],meta['field'],method,w)
    if meta['epoch']=='train':train[key]+=hist
    h=entropy(hist)
    ce=None
    if key in train and meta['epoch']=='test':
        m=train[key]+0.5
        ce=-(hist*np.log2(m/m.sum(axis=1,keepdims=True))).sum()/n
    info=mi(a,pred) if pred is not None and n>=8192 and meta['field']=='stress' else None
    emit(dict(**meta,predictor=method,values=n,width=w,entropy_bits=float(h.sum()),heldout_bits=ce,
              byte_pair_MI_bits=info,zero_fraction=float((x==0).mean()),significand_bits=h[:8].sum() if w==16 else None,
              sign_exponent_bits=h[8:10].sum() if w==16 else None,pad_bits=h[10:].sum() if w==16 else None))
    raw=x.tobytes()
    for kind in (['raw','shuffle','bitshuffle','split'] if w==16 else ['raw','shuffle','bitshuffle']):
        for level in ([1,3,6] if meta['field']=='stress' else [3]):
            t=time.perf_counter();cpu=time.process_time()
            if kind=='split':
                parts=split(raw,level);size=sum(map(len,parts))
            else:
                data=encode(raw,w,kind,level);size=len(data)
            mid=time.perf_counter()
            back=merge(parts,len(raw)) if kind=='split' else decode(data,len(raw),w,kind)
            if pred is not None:back=xor(back,pred.tobytes())
            end=time.perf_counter()
            assert back==a.tobytes()
            header=len(json.dumps([method,kind,level,w,n,digest(raw),digest(pred.tobytes()) if pred is not None else None]))
            codecs(dict(**meta,predictor=method,codec=kind,level=level,raw=len(raw),packed=size,
                        value_only=len(parts[0]) if kind=='split' else None,example_header=header,
                        encode_s=mid-t,decode_s=end-mid,cpu_s=time.process_time()-cpu))
def main():
    fp80()
    w=CachedRestartWriter(ROOT/'archive')
    inv=csvout('field_inventory');emit=csvout('entropy');codecs=csvout('codec_benchmarks')
    train=defaultdict(lambda:0);previous={};known=set()
    units={'clock':'s','u':'m','v':'m/s','stress':'Pa','geo/z':'m','geo/sea':'m','geo/mass':'kg','geo/basal_pressure':'Pa','geo/energy':'J','restart_envelope':'JSON bytes'}
    order=order_for(FiniteColumns(R40/'phase_reference'))
    for i,row in enumerate(R['checkpoints']):
        nominal={}
        for mode in MODES:
            key=row['manifests'][mode]
            for name,field in w.archive.manifest(key).items():
                dtype=np.dtype(field['dtype']);width=dtype.itemsize
                refs=field['chunks'];keys=[b['sha256'] for b in refs]
                stats=[w.archive.info(k) for k in keys]
                meta=dict(index=i,epoch='train' if i<12 else 'test',mode=mode,field=name)
                inv(dict(**meta,checkpoint=row['checkpoint'],manifest=key,dtype=dtype.str,shape=json.dumps(field['shape']),
                         raw=sum(s['raw_size'] for s in stats),packed=sum(s['packed_size'] for s in stats),
                         allocated=sum(w.archive.object_path(k).stat().st_blocks*512 for k in keys),
                         first_packed=sum(s['packed_size'] for s in stats if s['digest'] not in known),
                         depth=max(s['depth'] for s in stats),units=units.get(name,'native schema / UNKNOWN'),
                         owner='R44 SOURCE_global',tier='derived via columns' if name.startswith('geo/') and name not in ('geo/b','geo/sea','geo/mass') else 'retain',
                         support='face' if 128880 in field['shape'] else 'node' if 64442 in field['shape'] or 128884 in field['shape'] else 'aggregate'))
                known.update(keys)
                raw=w.archive.read_block(keys[0])
                a=sample(raw,width)
                predictors={'direct':None}
                old=previous.get((mode,name))
                if old is not None and old.shape==a.shape:predictors['previous']=old
                previous[mode,name]=a
                if mode=='nominal':nominal[name]=a
                elif nominal[name].shape==a.shape:predictors['nominal']=nominal[name]
                if name=='stress':
                    # First depth layer, Morton order followed by previous face of same component.
                    faces=np.frombuffer(raw,'u1',count=128880*3*width).reshape(128880,3,width)[order]
                    m=faces[:8192].reshape(-1,width)
                    prior=np.zeros_like(m);prior[3:]=m[:-3]
                    profile(meta,m,prior,'Morton_previous_face',train,emit,codecs)
                    profile(meta,m,None,'Morton_direct',train,emit,codecs)
                for method,p in predictors.items():profile(meta,a,p,method,train,emit,codecs)
        print('R44',i,flush=True)
    w.close()
    prior=CausalArchive(R43/'causal_archive',readonly=True)
    chunks=R42/'campaign/chunks'
    r42=json.loads((R42/'campaign/result.json').read_bytes())
    for i in [0,27,54]:
        row=r42['checkpoints'][i]
        for mode in MODES:
            key=row['payloads'][mode]['manifest']
            fields=manifest(chunks,key)
            anchor=prior.query(R['history_id'],R['branch_id'],mode,row['clock_s'])
            assert anchor['checkpoint']==row['checkpoint']
            for name,f in fields.items():
                ref=f['chunks'][0];raw,b=block(chunks,ref)
                old=prior.read_field(anchor['manifest'],name)
                assert old.tobytes()[:len(raw)]==raw
                a=sample(raw,np.dtype(f['dtype']).itemsize)
                profile(dict(index=i,epoch='R42_R43S',mode=mode,field=name),a,None,'direct',train,emit,codecs)
    prior.close()
    np.savez_compressed(W/'models.npz',**{'|'.join(map(str,k)):v for k,v in train.items()})
    for send in (inv,emit,codecs):send.file.close()
    print('PASS',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
if __name__=='__main__':main()
