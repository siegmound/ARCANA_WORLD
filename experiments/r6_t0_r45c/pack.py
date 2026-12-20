"""Experimental R45-C MSRS. One SQLite transaction per three-mode anchor."""
import sys
import json
from pathlib import Path
import numpy as np
from causal_archive import CausalArchive, json_bytes
from codec import encode, decode, digest
from historical_provider import HistoricalProvider

MODES = ('nominal', 'lower_viscosity', 'upper_viscosity')
LIMIT = 8 * 1024**2

def fp80():
    if sys.byteorder != 'little' or np.dtype('longdouble').itemsize != 16 or np.finfo(np.longdouble).nmant != 63:
        raise RuntimeError('requires x86 extended ABI')

def split(raw, level=3):
    fp80()
    a = np.frombuffer(raw, 'u1').reshape(-1, 16)
    return (encode(a[:, :10].tobytes(), 10, 'shuffle', level),
            encode(a[:, 10:].tobytes(), 6, 'shuffle', level))

def merge(parts, n):
    fp80()
    a = np.empty((n//16, 16), 'u1')
    for b, w, start in zip(parts, (10, 6), (0, 10)):
        a[:, start:start+w] = np.frombuffer(decode(b, len(a)*w, w, 'shuffle'), 'u1').reshape(-1,w)
    return a.tobytes()

class Pack(CausalArchive):
    """Blob journal and reference graph share the same crash boundary."""
    def __init__(self, root, readonly=True):
        super().__init__(Path(root), max_depth=1, readonly=readonly)
        if not readonly:
            self.db.executescript("""
            create table if not exists payloads (digest text primary key references objects, data blob, pad blob);
            create table if not exists common (checkpoint text primary key, marker blob, sha text);
            """)

    def store(self, raw, width, base=None):
        if not self.db.in_transaction or not 0 < len(raw) <= LIMIT:
            raise ValueError('transaction or size')
        key = digest(raw)
        if self.db.execute('select 1 from objects where digest=?',(key,)).fetchone():
            if self.read_block(key) != raw:
                raise ValueError('bad reference')
            return key, 0
        data = encode(raw, width, 'shuffle', 3)
        kind, pad, parent = 'shuffle', b'', None
        if width == 16:
            v, p = split(raw)
            if len(v)+len(p) < len(data):
                data, pad, kind = v, p, 'split'
        if base and self.info(base)['depth'] == 0 and self.info(base)['raw_size'] == len(raw):
            delta = encode(raw, width, 'xor_shuffle', 3, self.read_block(base))
            if len(delta)+64 < len(data)+len(pad):
                kind, data, pad, parent = 'xor_shuffle', delta, b'', base
        n = len(data)+len(pad)
        self.db.execute('insert into objects values(?,?,?,?,?,?,?,?,?)',
                        (key,len(raw),width,kind,3,parent,int(bool(parent)),n,digest(data+pad)))
        self.db.execute('insert into payloads values(?,?,?)',(key,data,pad))
        if self.read_block(key) != raw:
            raise ValueError('round trip')
        return key, n

    def read_block(self, key, seen=None):
        seen = seen or set()
        if seen or not isinstance(key,str):
            if key in seen or len(seen)>1 or not isinstance(key,str):
                raise ValueError('invalid depth')
        row = self.info(key)
        size, width, kind, parent = (row[k] for k in ('raw_size','width','codec','parent'))
        if not 0<size<=LIMIT or width not in (1,2,4,8,16) or size%width:
            raise ValueError('block shape')
        if kind not in ('shuffle','split','xor_shuffle') or (kind=='xor_shuffle')!=bool(parent) or row['depth']!=int(bool(parent)):
            raise ValueError('codec chain')
        data,pad = self.db.execute('select data,pad from payloads where digest=?',(key,)).fetchone()
        if len(data)+len(pad)!=row['packed_size'] or digest(data+pad)!=row['packed_sha']:
            raise ValueError('payload checksum')
        old = self.read_block(parent,seen|{key}) if parent else None
        raw = merge((data,pad),size) if kind=='split' else decode(data,size,width,kind,old)
        if digest(raw)!=key:
            raise ValueError('raw checksum')
        return raw

    def mark(self, cp, refs):
        if set(refs) != set(MODES):
            raise ValueError('incomplete branches')
        marker=json_bytes(refs)
        self.db.execute('insert into common values(?,?,?)',(cp,marker,digest(marker)))

    def domain_query(self,*args,**kwargs):
        row=super().domain_query(*args,**kwargs)
        item=self.db.execute('select marker,sha from common where checkpoint=?',(row['checkpoint'],)).fetchone()
        if not item or digest(item[0])!=item[1] or json.loads(item[0])[row['scenario']]!=row['manifest']:
            raise ValueError('invalid common marker')
        return row

    def recovery_inventory(self):
        missing=[r[0] for r in self.db.execute('select digest from objects except select digest from payloads')]
        names={r[0] for r in self.db.execute('select digest from manifests')}
        orphan=[p.stem for p in (self.root/'manifests').glob('*.json') if p.stem not in names]
        return dict(missing_committed=missing,unreachable_objects=[],unreachable_manifests=orphan,
                    pending_files=[str(p.relative_to(self.root)) for p in self.root.rglob('*.pending') if 'quarantine' not in p.parts])

class Provider(HistoricalProvider):
    def __init__(self,root,columns):
        self.archive=Pack(root)
        self.columns=columns
