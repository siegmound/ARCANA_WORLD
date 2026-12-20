"""Preserve original schedule bytes in one copy and measure separate compact indexed event records."""
from migrate import *
from codec import encode,decode
from pack import json_bytes
import struct
f=ROOT/'result.json'
raw=f.read_bytes()
bundles={'accepted':R['accepted'],'rejected':R['rejected'],'events':R['events'],'checkpoints':R['checkpoints']}
assert [len(x) for x in bundles.values()]==[44,8,163,44]
info={}
for name,rows in bundles.items():
    plain=[json_bytes(r) for r in rows]
    compressed=[encode(x,1,'raw',3) for x in plain]
    assert all(decode(y,len(x),1,'raw')==x for x,y in zip(plain,compressed))
    info[name]=dict(rows=len(rows),json_bytes=sum(map(len,plain)),record_zstd=sum(map(len,compressed)),
                    index_bytes=56*len(rows),grouped_record_bytes=sum(map(len,compressed[25:])))
packed=encode(raw,1,'raw',3)
assert decode(packed,len(raw),1,'raw')==raw
(W/'schedule.zst').write_bytes(packed)
(W/'schedule.json').write_text(json.dumps(dict(records=info,original=len(raw),compressed=len(packed),sha256=digest(raw),
    archive_sha=digest(packed),grouped_years=(R['clock_s']-R['checkpoints'][24]['clock_s'])/31557600),indent=2))
