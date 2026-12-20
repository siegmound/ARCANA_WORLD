"""Verify suspension and optional LFS recovery without executing historical launchers."""
from pathlib import Path
import json
import hashlib
import sys
import subprocess
import tarfile
import re
from check import BASE, require, git


def load(path):
    return json.loads(Path(path).read_bytes())


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def verify():
    receipt=load('SEAL_RECEIPT.json')
    items=load('PORTABLE_SEAL_MANIFEST.json')['items']
    require(len({x['id'] for x in items})==len(items),'duplicate IDs')
    require(receipt['manifest_sha256']==sha(Path('PORTABLE_SEAL_MANIFEST.json')),'manifest')
    require(receipt['parent']==BASE,'parent')
    state=load('CONTINUATION_STATE.json')
    require(state==load('PROJECT_LEDGER/CURRENT_STATE.json'),'state')
    require(state['last_restart_available'] is None and state['production_authorization']=='NOT_AUTHORIZED','authority')
    require(state['last_historical_physical_clock']==1047434469304.6006 and state['physical_advances']==0,'clock')
    old=git('show',BASE+':PROJECT_LEDGER/STATUS.md')
    require(Path('PROJECT_LEDGER/STATUS.md').read_bytes().endswith(old),'ledger')
    tracked = set(git('ls-files','-z').decode().split('\0'))
    for doc in ('README.md','PROJECT_LEDGER/README.md','PROJECT_LEDGER/INDEX.md','PROJECT_LEDGER/CURRENT_STATE.md',
                'ARCANA_SUSPENDED_CURRENT_STATE.md','RUNTIME_LOCK.md','RESOURCE_READINESS.md','LOSS_AND_LIMITATIONS.md','UNSEAL_AND_REBUILD.md'):
        for link in re.findall(r'\]\(([^)]+)\)',Path(doc).read_text()):
            if not link.startswith('https://'):
                target = Path(doc).parent/link.split('#')[0]
                require(target.exists() or str(target.resolve().relative_to(Path.cwd())) in tracked,link)
    public=Path(receipt['kit']['name'])
    require(sha(public)==receipt['kit']['sha256'],'public kit')
    with subprocess.Popen(['zstd','-qdc',public],stdout=subprocess.PIPE) as z:
        with tarfile.open(fileobj=z.stdout,mode='r|') as archive:
            seen=set()
            for item in archive:
                path=Path(item.name)
                require(not path.is_absolute() and '..' not in path.parts and item.isfile() and item.name not in seen,'kit path')
                seen.add(item.name)
                require(archive.extractfile(item).read()==path.read_bytes(),item.name)
        z.stdout.read()
        require(z.wait()==0 and len(seen)==receipt['kit']['files'],'kit inventory')
    if '--lfs' in sys.argv:
        base=Path(git('rev-parse','--git-common-dir').decode().strip())/'lfs/objects'
        for record in items:
            if record['type']=='Git LFS':
                h=record['sha256']
                p=base/h[:2]/h[2:4]/h
                require(p.stat().st_size==record['bytes'] and sha(p)==h,'LFS '+h)
    print('SEAL_METADATA_VERIFIED',len(items),'LFS_CHECKED' if '--lfs' in sys.argv else 'LFS_NOT_CHECKED')


if __name__=='__main__':
    verify()
