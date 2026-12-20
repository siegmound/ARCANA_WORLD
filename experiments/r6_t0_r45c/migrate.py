"""Non-advancing materialization from common R44 anchors only."""
from pathlib import Path
import os,json,time,sys
import numpy as np
from pack import Pack,Provider,MODES,LIMIT,fp80
from historical_provider import HistoricalRequest
from codec import digest
from msrs import minimal,reconstruct,numeric_bits
from replay_msrs import bits_state
from run_r44 import unpack
from chunks import flatten
from vertical import FiniteColumns
from spatial_query import morton
from verification_cache import CachedRestartWriter

F=Path(os.environ['F'])
W=Path(os.environ['W'])
ROOT=F/'guard-transfer'
R=json.loads((ROOT/'result.json').read_bytes())
BASE=F.parents[2]
R40=next(BASE.glob('ARCANA_R6_T0_R40_CONTINUATION_NEW01/fair-fresh-restore/*'))
R42=next(BASE.glob('ARCANA_R6_T0_R42_DELIVERY_NEW01/fair-fresh-restore/*'))
R43=next(BASE.glob('ARCANA_R6_T0_R43S_DELIVERY_NEW01/fair-fresh-restore/*'))
SELECT=(0,1,3,4,24,25,42,43)
assert R['final_checkpoint']=='r6checkpoint_ad7337d039d61a10f3bf31901e5e0a091521454648da8a0d9a12d8d76eea80be'
assert R['clock_s']==1047434469304.6006 and len(R['checkpoints'])==44

def order_for(columns):
    faces=np.asarray(columns.mesh.triangles)-1
    centres=columns.radial[faces].mean(axis=1)
    centres/=np.linalg.norm(centres,axis=1)[:,None]
    return morton(np.asarray(centres,float)).astype(np.int64)

def load(a,key,columns):
    state={name:a.read_field(key,name) for name in a.manifest(key) if not name.startswith('geo/') and name!='restart_envelope'}
    state['clock']=float(state['clock'])
    state['geo']={name:a.read_field(key,'geo/'+name) for name in ('b','sea','mass')}
    if 'geo/z' in a.manifest(key):
        geo={name[4:]:a.read_field(key,name) for name in a.manifest(key) if name.startswith('geo/')}
        geo['chemical']=tuple(geo.pop('chemical/'+str(j)) for j in range(4))
        state['geo']=geo
        return state
    return reconstruct(state,columns)

def put(a,x,name,order,perm,mesh,base):
    x=np.asarray(x)
    w=x.dtype.itemsize
    if x.dtype.hasobject:raise TypeError(name)
    meta=dict(dtype=x.dtype.str,shape=list(x.shape),chunks=[])
    stride=w
    if name=='stress':
        x=np.ascontiguousarray(x.transpose(1,0,2)[order])
        stride=w*x.shape[1]*x.shape[2]
        meta['layout']=dict(kind='face_major_morton',permutation_sha256=perm,mesh_sha256=mesh,storage_shape=list(x.shape))
    buf=memoryview(x).cast('B')
    n=0
    for j,k in enumerate(range(0,len(buf),LIMIT//stride*stride)):
        b=bytes(buf[k:k+LIMIT//stride*stride])
        parent=None
        if base and base['dtype']==meta['dtype'] and base['shape']==meta['shape'] and base.get('layout')==meta.get('layout'):
            parent=base['chunks'][j]['sha256']
        key,cost=a.store(b,w,parent)
        n+=cost
        meta['chunks'].append(dict(sha256=key,bytes=len(b)))
    return meta,n

def migrate(dest,indices=SELECT):
    fp80()
    dest.mkdir()
    writer=CachedRestartWriter(ROOT/'archive')
    columns=FiniteColumns(R40/'phase_reference')
    order=order_for(columns)
    a=Pack(dest,False)
    with (W/'migration.jsonl').open('x') as out:
        for i in indices:
            row=R['checkpoints'][i];cp=row['checkpoint']
            assert writer.committed(cp)['manifests']==row['manifests']
            records=[];refs={};nominal={}
            t=time.monotonic()
            with a.db:
                a.db.execute('begin immediate')
                perm,shared=a.store(order.tobytes(),8)
                for mode in MODES:
                    orig=unpack(writer,cp,mode)
                    check=bits_state(reconstruct(minimal(orig),columns))
                    changed=[k for k,h in bits_state(orig).items() if check.get(k)!=h]
                    data=dict(flatten(orig if changed else minimal(orig)))
                    data['restart_envelope']=writer.query(cp,mode,'restart_envelope')
                    fields={};sizes={}
                    start=time.monotonic()
                    for name,v in sorted(data.items()):
                        fields[name],sizes[name]=put(a,v,name,order,perm,columns.mesh.normalized_sha256,nominal.get(name))
                    if mode=='nominal':nominal=fields
                    identity=(R['history_id'],R['branch_id'],mode,str(row['clock_s']),row['clock_s'])
                    key=a.publish(identity,fields,cp,row['parent'],'EXACT_RECONSTRUCTED_STATE')
                    refs[mode]=key
                    enc=time.monotonic()-start
                    start=time.monotonic()
                    actual=load(a,key,columns)
                    assert bits_state(actual)==bits_state(orig)
                    assert actual['stress'].tobytes()==orig['stress'].tobytes()
                    assert a.read_field(key,'restart_envelope').tobytes()==data['restart_envelope'].tobytes()
                    records.append(dict(mode=mode,full_geometry_due_to=changed,manifest=key,source=row['manifests'][mode],bytes=sizes,encode_s=enc,
                                        restore_s=time.monotonic()-start,numeric_bits_exact=True,raw_stress=True))
                a.mark(cp,refs)
            provider=Provider(dest,columns)
            for record in records:
                m=record['mode']
                elapsed={}
                for name,ids in [('stress',(0,9,7312,24744959)),('geo/z',(0,34,64441)),('u',(1,1000))]:
                    start=time.monotonic()
                    answer=provider.query(HistoricalRequest(R['history_id'],R['branch_id'],m,row['clock_s'],name,ids))
                    elapsed[name]=time.monotonic()-start
                    assert answer['checkpoint']==cp
                    want=writer.query(cp,m,name,ids)
                    assert numeric_bits(answer['values'])==numeric_bits(want)
                record['selective_s']=elapsed
            assert provider.query(HistoricalRequest(R['history_id'],R['branch_id'],'nominal',row['clock_s']-1,'u'))['authority']=='UNKNOWN'
            provider.archive.close()
            rec=dict(index=i,checkpoint=cp,rows=records,shared=shared,wall_s=time.monotonic()-t,
                     allocated=sum(p.stat().st_blocks*512 for p in (dest,*dest.rglob('*'))))
            print(json.dumps(rec),file=out,flush=True)
            print('PASS',i,rec['allocated'],flush=True)
    assert not any(a.recovery_inventory().values())
    a.close();writer.close()

if __name__=='__main__':migrate(W/'msrs_v2')
