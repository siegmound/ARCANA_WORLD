"""Offline restorer. Verify every file and interrogate every restored MSRS mode."""
import hashlib,sys,json
from pathlib import Path

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def verify(root,expected):
    manifest=root/'MANIFEST.json'
    if sha(manifest)!=expected:raise ValueError('manifest mismatch')
    inventory=json.loads(manifest.read_bytes())['files']
    actual=set()
    for path in root.rglob('*'):
        if path.is_symlink():raise ValueError('unexpected link')
        if path.is_file() and path!=manifest:actual.add(str(path.relative_to(root)))
    if actual!=set(inventory):raise ValueError('unexpected inventory')
    for name,h in inventory.items():
        if sha(root/name)!=h:raise ValueError(name)
    print('EXACT',len(actual),expected,flush=True)

def native(root):
    from migrate import Pack,R,MODES,load,FiniteColumns,R40,CachedRestartWriter,ROOT,unpack,bits_state,SELECT
    from codec import decode,digest
    columns=FiniteColumns(R40/'phase_reference')
    writer=CachedRestartWriter(ROOT/'archive')
    sch=json.loads((root/'schedule.json').read_bytes())
    raw=decode((root/'schedule.zst').read_bytes(),sch['original'],1,'raw')
    assert digest(raw)==sch['sha256']==sha(ROOT/'result.json')
    for folder,ids in [('msrs_v2',SELECT),('heldout41/msrs_v2',(41,)),('numerical',(42,43))]:
        a=Pack(root/folder)
        assert not any(a.recovery_inventory().values())
        for i in ids:
            row=R['checkpoints'][i];cp=row['checkpoint']
            for m in MODES:
                hit=a.domain_query(R['history_id'],R['branch_id'],m,'geodynamics','SOURCE_global',0,row['clock_s'])
                assert hit['checkpoint']==cp
                key=hit['manifest']
                x=load(a,key,columns);y=unpack(writer,cp,m)
                assert bits_state(x)==bits_state(y)
                if folder!='numerical':assert x['stress'].tobytes()==y['stress'].tobytes()
                assert a.read_field(key,'restart_envelope').tobytes()==writer.query(cp,m,'restart_envelope').tobytes()
            print('RESTORED',folder,i,flush=True)
        a.close()
    writer.close()

if __name__=='__main__':
    root=Path(sys.argv[1])
    verify(root,sys.argv[2])
    if sys.argv[3:]==['native']:native(root)
