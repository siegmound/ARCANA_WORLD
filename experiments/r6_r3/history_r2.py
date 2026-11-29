"""Durable content addressed checkpoints and experimental spacetime catalog."""
from base import *
import sqlite3, zlib, lzma, os, tempfile, subprocess, shutil, time
import numpy as np

def digest(data):
    return hashlib.sha256(data).hexdigest()

class Archive:
    def __init__(self,path):
        self.path=Path(path)
        self.path.mkdir(exist_ok=True)
        (self.path/'chunks').mkdir(exist_ok=True)
        self.db=sqlite3.connect(self.path/'catalog')
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.execute('CREATE TABLE IF NOT EXISTS states(id TEXT PRIMARY KEY, manifest TEXT)')

    @staticmethod
    def validate_graph(graph):
        active=set(); done=set()
        def visit(k):
            if k in done:return
            if k in active:raise ValueError('LINEAGE_CYCLE')
            if k not in graph:raise ValueError('PARENT_MISSING')
            active.add(k)
            for p in graph[k]:visit(p)
            active.remove(k);done.add(k)
        for k in graph:visit(k)

    def chunk(self,data,codec):
        if codec not in CON['C']['codecs']:raise ValueError('CODEC')
        h=digest(data)
        dest=self.path/'chunks'/f'{h}.{codec}'
        if not dest.exists():
            packed=zlib.compress(data,6) if codec=='zlib6' else lzma.compress(data,preset=3)
            with tempfile.NamedTemporaryFile(dir=dest.parent,delete=False) as f:
                f.write(packed);f.flush();os.fsync(f.fileno())
            os.replace(f.name,dest)
            fd=os.open(dest.parent,os.O_DIRECTORY)
            try:os.fsync(fd)
            finally:os.close(fd)
        return [h,codec,len(data)]

    def read(self,ref):
        h,codec,n=ref
        if codec not in CON['C']['codecs']:raise ValueError('CODEC')
        data=(self.path/'chunks'/f'{h}.{codec}').read_bytes()
        raw=zlib.decompress(data) if codec=='zlib6' else lzma.decompress(data)
        if len(raw)!=n or digest(raw)!=h:raise ValueError('CHUNK_INTEGRITY')
        return raw

    def build(self,source,files,codec,metadata):
        records={}
        for rel,expected in files.items():
            raw=(source/rel).read_bytes()
            assert digest(raw)==expected
            step=CON['C']['chunk_bytes']
            records[rel]={'sha':expected,'chunks':[self.chunk(raw[i:i+step],codec)
                                                   for i in range(0,len(raw),step)]}
        return dict(files=records,**metadata)

    def publish(self,key,manifest):
        catalog={k:json.loads(m)['parents'] for k,m in self.db.execute('SELECT * FROM states')}
        catalog[key]=manifest['parents']
        self.validate_graph(catalog)
        with self.db:self.db.execute('INSERT INTO states VALUES (?,?)',(key,json.dumps(manifest)))

    def restore(self,key,dest):
        row=self.db.execute('SELECT manifest FROM states WHERE id=?',(key,)).fetchone()
        if row is None:raise ValueError('UNCOMMITTED')
        for rel,rec in json.loads(row[0])['files'].items():
            destfile=dest/rel
            if not destfile.resolve().is_relative_to(dest.resolve()):raise ValueError('PATH')
            raw=b''.join(self.read(c) for c in rec['chunks'])
            assert digest(raw)==rec['sha']
            destfile.parent.mkdir(parents=True,exist_ok=True)
            with destfile.open('xb') as f:f.write(raw)

    def query(self,domain,time,bbox):
        hits=[]
        for key,data in self.db.execute('SELECT * FROM states'):
            record=json.loads(data)
            region=record.get('bbox')
            if record.get('domain')!=domain or record.get('time')!=time or region is None:continue
            if bbox[0]<=region[1] and bbox[1]>=region[0] and bbox[2]<=region[3] and bbox[3]>=region[2]:
                hits.append(key)
        return {'semantics':'stored_exact' if hits else 'missing_resolution','matches':hits}

def native(store,g46):
    first=g46/'restart_first_p1_NEW03'
    receipt=json.loads((first/'CHECKPOINT_LINEAGE.json').read_text())
    assert receipt['serialized_time_s']==.001 and receipt['next_step_s']==.001
    src=first/'output/restart'
    outer=json.loads((g46/'MANIFEST.json').read_text())['files']
    files={str(p.relative_to(src)):outer[str(p.relative_to(g46))] for p in src.rglob('*') if p.is_file()}
    case=ROOT/'restart'
    case.mkdir()
    meta={'parents':[],'domain':'G46_synthetic_seconds','time':.001,'bbox':None,'canonical_epoch':None}
    for codec in CON['C']['codecs']:
        rec=store.build(src,files,codec,meta)
        store.publish(codec,rec)
        store.restore(codec,case/codec)
    old=g46/'restart_resume_p1_NEW03'
    for p in [old/'input.prm',*old.glob('*.so')]:
        assert sha(p)==outer[str(p.relative_to(g46))]
        shutil.copy2(p,case/p.name)
    (case/'tmp').mkdir()
    (case/'output').mkdir()
    shutil.copytree(case/'zlib6',case/'output/restart')
    frozen=json.loads((old/'config.json').read_text())
    args=frozen['argv']
    assert args[4:6]==['-np','1'] or args[3:5]==['-np','1']
    assert args[-3].endswith('/rank.sh')
    args=args[:-4]+args[-2:]
    previous=frozen['environment']
    env={**os.environ,**{k:v for k,v in previous.items() if k not in ['HOME','USER','TMPDIR']},'TMPDIR':str(case/'tmp')}
    started=time.perf_counter()
    with (case/'stdout').open('w') as out,(case/'stderr').open('w') as err:
        result=subprocess.run(args,cwd=case,env=env,stdout=out,stderr=err,timeout=600)
    verdict={'restored_byte_exact':True,'files':files,'exit_code':result.returncode,'wall_s':time.perf_counter()-started,'native_restart_pass':False}
    if result.returncode==0:
        ref=g46/'restart_reference_p1_NEW03/output'
        name='G46R_checkpoint_s2_r0'
        new=case/'output'
        a,b=[np.loadtxt(p/(name+'_STATE.dat'),ndmin=2) for p in [ref,new]]
        assert (ref/(name+'_BASIS.dat')).read_bytes()==(new/(name+'_BASIS.dat')).read_bytes()
        assert np.array_equal(a[:,:2],b[:,:2])
        fields=[]
        for comp in np.unique(a[:,1]):
            mask=a[:,1]==comp
            for col in [2,3,4]:fields.append(np.linalg.norm(a[mask,col]-b[mask,col])/max(np.linalg.norm(a[mask,col]),1))
        sa,sb=[np.loadtxt(p/(name+'_SUMMARY.dat'),ndmin=2)[0] for p in [ref,new]]
        integrals=max(abs(sa[5:]-sb[5:])/np.maximum(abs(sa[5:]),1))
        verdict.update(max_fields=max(fields),max_integrals=integrals,time=sb[1],steps=sb[2],
                       native_restart_pass=max(fields)<=1e-8 and integrals<=1e-8 and sb[1]==.002 and sb[2]==2)
    for rel,h in files.items():assert sha(src/rel)==h
    return verdict

if __name__=='__main__':
    bounded()
    store=Archive(ROOT/'history')
    try:
        result=native(store,parent('G46_CONSTRAINED'))
    except Exception as e:
        result={'error':repr(e),'native_restart_pass':False}
    report('C_native.json',result)
