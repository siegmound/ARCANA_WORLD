"""Parity comparator with the real R45-C Pack, Morton stress and numeric slots."""
from materialize import *
from migrate import put as put_field,load as read_state
from pack import LIMIT as old_limit
from collections import Counter
import migrate
DEST=W.parent/'comparison'
def build():
 t0=time.monotonic();DEST.mkdir()
 columns=FiniteColumns(R40/'phase_reference');order=order_for(columns);mesh=columns.mesh.normalized_sha256
 a=Pack(DEST,False);writer=CachedRestartWriter(ROOT/'archive')
 oracle={(x['i'],x['mode']):x['fields'] for x in map(json.loads,(W/'oracle.jsonl').read_text().splitlines())}
 with (W/'comparison.jsonl').open('x') as out:
  for i,cp in enumerate(R['checkpoints']):
   start=time.monotonic();assert start-t0<14000 and FILE.stat().st_size+sum(p.stat().st_blocks*512 for p in DEST.rglob('*'))<47e9
   refs={};nominal={};records={}
   with a.db:
    a.db.execute('begin immediate')
    perm,shared=a.store(order.tobytes(),8)
    for m in MODES:
     src=unpack(writer,cp['checkpoint'],m);assert bits_state(src)==oracle[i,m]
     data=dict(flatten(src if (i,m) in [(0,'nominal'),(41,'upper_viscosity')] else minimal(src)))
     data['restart_envelope']=writer.query(cp['checkpoint'],m,'restart_envelope')
     fields={};sizes={}
     for name,v in sorted(data.items()):
      v=np.asarray(v);v=np.frombuffer(canonical(v),v.dtype).reshape(v.shape)
      fields[name],sizes[name]=put_field(a,v,name,order,perm,mesh,nominal.get(name) if name!='restart_envelope' else None)
     if m=='nominal':nominal=fields
     key=a.publish((R['history_id'],R['branch_id'],m,str(cp['clock_s']),cp['clock_s']),fields,cp['checkpoint'],cp['parent'],'EXACT_RECONSTRUCTED_STATE')
     refs[m]=key
     assert bits_state(read_state(a,key,columns))==oracle[i,m]
     assert a.read_field(key,'restart_envelope').tobytes()==data['restart_envelope'].tobytes()
     records[m]=sizes
    a.mark(cp['checkpoint'],refs)
   print(json.dumps(dict(i=i,refs=refs,sizes=records,shared=shared,wall=time.monotonic()-start,allocated=sum(p.stat().st_blocks*512 for p in DEST.rglob('*')))),file=out,flush=True)
 a.close();writer.close()
def closure():
 a=Pack(DEST);masks=Counter();heads=[];seen=set()
 def add(k,i):
  masks[k]|=1<<i
  if k not in seen:
   seen.add(k)
 for r in lines():
  i=r['i'];head=0
  for m,k in r['refs'].items():
   f=a.manifest(k);head+=len(js(f))
   for name,meta in f.items():
    if name=='stress':add(meta['layout']['permutation_sha256'],i)
    for ref in meta['chunks']:add(ref['sha256'],i)
  heads.append(head)
 records=list(a.db.execute('select * from objects'))
 for k,_,_,_,_,parent,depth,_,_ in records:
  if parent:
   assert depth==1;masks[parent]|=masks[k]
 weights=Counter()
 for k,_,_,_,_,_,_,n,_ in records:assert masks[k];weights[masks[k]]+=n
 for i,v in enumerate(heads):weights[1<<i]+=v
 margin=sum(p.stat().st_blocks*512 for p in [DEST,*DEST.rglob('*')])-sum(weights.values());assert margin>0
 save('reference_closures.json',dict(groups=sorted(weights.items()),index_upper=margin,header=heads,objects=len(records)))
 a.close()
def lines():return list(map(json.loads,(W/'comparison.jsonl').read_text().splitlines()))
if __name__=='__main__':build();closure()
