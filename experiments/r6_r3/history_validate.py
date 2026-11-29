from history_r2 import *
from collections import defaultdict

def verify_checkpoints():
    g15=parent('G15R')
    raw=json.loads((g15/'MANIFEST.json').read_text())['files']
    by_hash=defaultdict(list)
    for name,h in raw.items():
        if name.endswith('MANIFEST.json'):by_hash[h].append(name)
    variant=json.loads((CODE/'history_addendum.json').read_text())
    targets=[g15/name for name in variant['checkpoints']]
    results=[]
    for codec in CON['C']['codecs']:
        store=Archive(ROOT/('G15_'+codec))
        graph={}
        def ancestry(h):
            if h in graph:return
            names=by_hash[h]
            if not names:raise ValueError('PARENT_MISSING:'+h)
            path=g15/names[0]
            assert sha(path)==h
            data=json.loads(path.read_text())
            previous=data.get('lineage',{}).get('parent')
            if isinstance(previous,dict):raise ValueError('LINEAGE_FORMAT')
            graph[h]=[previous] if previous else []
            if previous:ancestry(previous)
        keys=[sha(p/'MANIFEST.json') for p in targets]
        for h in keys:ancestry(h)
        store.validate_graph(graph)
        for h,ps in graph.items():
            if h not in keys:
                store.db.execute('INSERT INTO states VALUES (?,?)',(h,json.dumps({'parents':ps,'files':{},'metadata_only':True})))
        store.db.commit()
        logical=0; chunks=0
        start=time.perf_counter()
        last=None
        for src,key in zip(targets,keys):
            data=json.loads((src/'MANIFEST.json').read_text())
            files={**data['files'],'MANIFEST.json':key}
            assert all(raw[str((src/n).relative_to(g15))]==h for n,h in files.items())
            pack=json.loads((src/'package.json').read_text())
            coords=np.array([p['runtime_lat_lon_deg'] for p in pack['G4_mapping']['nodes']])
            box=[coords[:,0].min(),coords[:,0].max(),coords[:,1].min(),coords[:,1].max()]
            t=data['elapsed_years']
            assert last is None or t>last
            last=t
            logical+=sum((src/n).stat().st_size for n in files)
            meta=dict(parents=graph[key],domain='G15_regional_elapsed_years',
                      bbox=box,frame=pack['frame'],time=t,canonical_epoch=None,
                      uncertainty=None,mask_policy='preserve original opaque checkpoint and source metadata')
            rec=store.build(src,files,codec,meta)
            chunks+=sum(len(r['chunks']) for r in rec['files'].values())
            store.publish(key,rec)
            assert store.query(meta['domain'],t,box)['matches']==[key]
            assert store.query('WORLD_HISTORY',t,box)['semantics']=='missing_resolution'
            restore=ROOT/'recovered_g15'/codec/key
            store.restore(key,restore)
            assert all(sha(restore/n)==h for n,h in files.items())
        unique=list((store.path/'chunks').iterdir())
        results.append(dict(codec=codec,logical_bytes=logical,compressed_bytes=sum(p.stat().st_size for p in unique),
                 chunk_references=chunks,unique_chunks=len(unique),elapsed_years=[json.loads((x/'MANIFEST.json').read_text())['elapsed_years'] for x in targets],
                 full_lineage_nodes=len(graph),seconds=time.perf_counter()-start,restores_exact=True))
    return results

def interruptions():
    path=ROOT/'disruption'
    archive=Archive(path)
    data=b'checkpoint payload'*1000
    a=archive.chunk(data,'zlib6')
    b=archive.chunk(data,'lzma3')
    assert a[0]==b[0] and archive.read(a)==archive.read(b)==data
    script="""import sqlite3,os,sys
db=sqlite3.connect(sys.argv[1])
db.execute('INSERT INTO states VALUES (?,?)',('interrupted','{}'))
os._exit(33)
"""
    archive.db.close()
    child=subprocess.run([sys.executable,'-c',script,str(path/'catalog')],check=False)
    archive=Archive(path)
    assert child.returncode==33 and archive.db.execute('SELECT count(*) FROM states').fetchone()[0]==0
    assert archive.read(a)==data
    archive.publish('interrupted',dict(parents=[],files={'data':dict(sha=digest(data),chunks=[a])}))
    archive.restore('interrupted',ROOT/'interruption_recovery')
    assert (ROOT/'interruption_recovery/data').read_bytes()==data
    errors=[]
    for graph in [{'a':['missing']},{'a':['b'],'b':['a']}]:
        try:archive.validate_graph(graph)
        except ValueError as e:errors.append(str(e))
    assert errors==['PARENT_MISSING','LINEAGE_CYCLE']
    return dict(crash_exit=33,uncommitted_hidden=True,orphan_chunk_reusable=True,
                codec_roundtrip=True,negative_lineage=errors,
                interpolation_semantics='derived_refinement; no new physical resolution',
                replay_semantics='G46 continuation of existing synthetic state at existing resolution',
                new_physical_resolution=False)

if __name__=='__main__':
    bounded()
    report('C_durability.json',interruptions())
    try:
        rows=verify_checkpoints()
        report('C_G15.json',dict(status='PASS',layouts=rows))
    except Exception as e:
        report('C_G15.json',dict(status='FAIL',error=repr(e)))
