"""Compute a portable commitment to each class of baseline Git blobs."""
import collections
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from check import BASE, HERE, git, require


def group(path):
    if path.startswith('visualization/'):
        return 'Viewer'
    if path.startswith(('docs/', 'PROJECT_LEDGER/')):
        return 'docs-ledger'
    if path.startswith('tests/'):
        return 'tests'
    if path.startswith(('src/', 'scripts/', 'experiments/')):
        return 'simulator'
    if path.startswith('external/'):
        return 'upstream'
    if path.startswith('outputs/'):
        return 'tracked-results'
    if path.startswith(('contracts/', 'authority/')):
        return 'authority'
    return 'other'


def build():
    groups = collections.defaultdict(list)
    unique = {}
    links = []
    with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        for record in git('ls-tree','-rz',BASE).split(b'\0')[:-1]:
            head, raw = record.split(b'\t',1)
            mode, kind, oid = head.decode().split()
            path = raw.decode()
            require(kind == 'blob', 'non-blob dependency')
            if oid not in unique:
                proc.stdin.write(oid.encode()+b'\n')
                proc.stdin.flush()
                seen, label, size = proc.stdout.readline().decode().split()
                require((seen,label)==(oid,'blob'), 'git object')
                data = proc.stdout.read(int(size))
                require(len(data)==int(size) and proc.stdout.read(1)==b'\n','truncated')
                if data.startswith(b'version https://git-lfs.github.com/spec/'):
                    raise ValueError('baseline unexpectedly requires LFS')
                unique[oid]=(int(size),hashlib.sha256(data).hexdigest(),
                    bool(re.search(rb'/(home|mnt|scratch|opt)/[\w.-]+/', data)) if
                    path.endswith(('.py','.sh','.cpp','.f90','.ps1')) else False)
            size,digest,absolute = unique[oid]
            if absolute:
                links.append(path)
            groups[group(path)].append([path,mode,oid,size,digest])
        proc.stdin.close()
        require(proc.wait()==0,'git reader')
    return dict(commit=BASE, absolute_path_review=links, unique_blobs=len(unique),
                unique_bytes=sum(v[0] for v in unique.values()), groups={
                name:dict(count=len(rows), bytes=sum(r[3] for r in rows),
                sha256=hashlib.sha256(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode()).hexdigest())
                for name,rows in groups.items()})


if __name__ == '__main__':
    data=build()
    if sys.argv[1:]==['--print']:
        print(json.dumps(data,indent=2,sort_keys=True))
    else:
        require(data==json.loads((HERE/'baseline_inventory.json').read_bytes()),'inventory')
        print('GIT_BLOB_INVENTORY_PASS',data['unique_blobs'],data['unique_bytes'])
