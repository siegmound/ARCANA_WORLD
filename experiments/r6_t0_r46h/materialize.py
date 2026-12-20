"""Nonproductive CAS pilot. Rebuild only from the verified R44 authority."""
from migrate import *
from inventory import read,put as save
from hch import *
from arcana_g47_archive import sha
from msrs import numeric_bits
import resource
FILE=W.parent/'pilot.sqlite'
def checkpoint(i):return R['checkpoints'][i]
def recover(db,fields,columns):
 s={k:db.field(meta) for k,meta in fields.items() if not k.startswith('geo/') and k!='restart_envelope'}
 s['clock']=float(s['clock']);geo={k[4:]:db.field(meta) for k,meta in fields.items() if k.startswith('geo/')}
 s['geo']=geo
 if 'z' in geo:
  geo['chemical']=tuple(geo.pop('chemical/'+str(j)) for j in range(4));return s
 return reconstruct(s,columns)
def storage(db):
 return db.sql.execute('select count(*),sum(length(payload)),max(depth),count(parent) from objects').fetchone()
def materialize():
 assert __debug__ and (W/'isolated.pass').exists() and sha(W/'oracle.jsonl')==read(W/'freeze.json')['oracle']
 oracle={(x['i'],x['mode']):x['fields'] for x in map(json.loads,(W/'oracle.jsonl').read_text().splitlines())}
 units={f['field']:f['units'] for f in read(W/'field_contract.json')['fields']}
 policy=read(W/'policy.json')
 columns=FiniteColumns(R40/'phase_reference');mesh=columns.mesh.normalized_sha256
 a=History(FILE,True,mesh);w=CachedRestartWriter(ROOT/'archive',cache_bytes=800000000)
 previous={};pins=[];t0=time.monotonic()
 with (W/'materialization.jsonl').open('x') as out:
  for i,cp in enumerate(R['checkpoints']):
   start=time.monotonic();assert start-t0<14000 and (not i or FILE.stat().st_size<42e9)
   assert w.committed(cp['checkpoint'])['manifests']==cp['manifests']
   anchor=i in (0,1,3,4,24,25,41,42,43) or i%8==0
   fields={};metrics={};logical=0
   with a.sql:
    a.sql.execute('begin immediate')
    for m in MODES:
     t=time.monotonic();src=unpack(w,cp['checkpoint'],m);assert bits_state(src)==oracle[i,m]
     data=dict(flatten(src if (i,m) in [(0,'nominal'),(41,'upper_viscosity')] else minimal(src)))
     data['restart_envelope']=w.query(cp['checkpoint'],m,'restart_envelope')
     t1=time.monotonic();f={};sizes={};orig=0
     for name,v in sorted(data.items()):
      v=np.asarray(v);dtype=v.dtype.str;shape=list(v.shape);n=size(dtype,shape);width=v.itemsize
      domain=js([name,units[name],dtype,shape]).decode()
      buf=canonical(v);assert len(buf)==n;orig+=n
      prev=None if anchor else previous[m][name]
      if prev and prev[:2]!=[dtype,shape]:prev=None
      stride=width*3 if name=='stress' else width;limit=LIMIT//stride*stride
      keys=[];packed=0
      for j,pos in enumerate(range(0,n,limit)):
       x=buf[pos:pos+limit];parent=prev[2][j] if prev else None
       k=a.store(x,width,domain,parent,1,policy[name]);keys.append(k)
       packed+=a.sql.execute('select length(payload) from objects where id=?',(k,)).fetchone()[0]
      f[name]=[dtype,shape,keys];sizes[name]=packed
     fields[m]=f;logical+=orig;metrics[m]=dict(read=t1-t,encode=time.monotonic()-t1,raw=orig,sizes=sizes)
    pin=a.publish(i,cp,fields)
   pins.append(pin);previous=fields
   for m in MODES:
    t=time.monotonic();f=a.frame(i,cp,pin)[m];back=recover(a,f,columns)
    assert bits_state(back)==oracle[i,m]
    assert a.field(f['restart_envelope']).tobytes()==w.query(cp['checkpoint'],m,'restart_envelope').tobytes()
    metrics[m]['restore']=time.monotonic()-t
   print(json.dumps(dict(i=i,l1=anchor,pin=pin,metrics=metrics,allocated=FILE.stat().st_blocks*512,logical=logical,wall=time.monotonic()-start,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024)),file=out,flush=True)
 a.sql.execute('pragma integrity_check').fetchone()==('ok',) or sys.exit(1)
 save('cas.json',dict(pins=pins,mesh=mesh,objects=storage(a),seconds=time.monotonic()-t0,allocated=FILE.stat().st_blocks*512,bytes=FILE.stat().st_size))
 w.close();a.sql.close()
if __name__=='__main__':materialize()
