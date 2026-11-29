"""Content-addressed experimental store; opaque checkpoints and indexed arrays distinct."""
import sqlite3,zlib,lzma,hashlib,json,time
from pathlib import Path
import numpy as np
class StoreError(ValueError):pass
def digest(b):return hashlib.sha256(b).hexdigest()
class Store:
 def __init__(self,path,chunk=65536,codec='zlib6',create=False):
  self.path=Path(path);self.chunk=chunk;self.codec=codec
  if create:self.path.mkdir(exist_ok=False);(self.path/'objects').mkdir()
  self.db=sqlite3.connect(self.path/'catalog.sqlite');self.db.execute('PRAGMA foreign_keys=ON')
  if create:
   self.db.executescript('CREATE TABLE objects(hash TEXT PRIMARY KEY,raw INTEGER,compressed INTEGER);CREATE TABLE entries(id TEXT PRIMARY KEY,kind TEXT,meta TEXT,hash TEXT,chunks TEXT);CREATE TABLE commits(id TEXT PRIMARY KEY,meta TEXT);');self.db.commit()
 def put(self,name,raw,kind,meta):
  if meta.get('semantics')!='stored_exact':raise StoreError('WRITE_REQUIRES_EXACT_SOURCE')
  chunks=[]
  for start in range(0,len(raw),self.chunk):
   b=raw[start:start+self.chunk];h=digest(b);chunks.append(h);file=self.path/'objects'/h
   if not file.exists():
    packed=zlib.compress(b,6) if self.codec=='zlib6' else lzma.compress(b,preset=3);file.write_bytes(packed);self.db.execute('INSERT INTO objects VALUES(?,?,?)',(h,len(b),len(packed)))
  m=dict(meta,codec=self.codec,chunk_bytes=self.chunk,bytes=len(raw));self.db.execute('INSERT INTO entries VALUES(?,?,?,?,?)',(name,kind,json.dumps(m,sort_keys=True),digest(raw),json.dumps(chunks)));self.db.commit()
 def row(self,name):
  row=self.db.execute('SELECT kind,meta,hash,chunks FROM entries WHERE id=?',(name,)).fetchone()
  if row is None:raise StoreError('MISSING_ENTRY')
  return row[0],json.loads(row[1]),row[2],json.loads(row[3])
 def block(self,h,codec):
  p=self.path/'objects'/h
  if not p.is_file():raise StoreError('MISSING_CHUNK')
  try:raw=zlib.decompress(p.read_bytes()) if codec=='zlib6' else lzma.decompress(p.read_bytes())
  except Exception as e:raise StoreError('CORRUPT_COMPRESSED_CHUNK') from e
  if digest(raw)!=h:raise StoreError('CHUNK_HASH')
  return raw
 def get(self,name):
  kind,m,h,chunks=self.row(name);raw=b''.join(self.block(c,m['codec']) for c in chunks)
  if len(raw)!=m['bytes'] or digest(raw)!=h:raise StoreError('ENTRY_HASH')
  return raw,m
 def slice(self,name,start,stop,*,epoch_domain=None,epoch=None,region=None):
  kind,m,h,chunks=self.row(name)
  if kind!='array':raise StoreError('NOT_AN_ARRAY')
  if epoch_domain is not None and (epoch_domain!=m['epoch_domain'] or epoch!=m['epoch']):return {'semantics':'missing_resolution','reason':'epoch_outside_stored_domain','data':None}
  if region is not None and region!=m['region']:return {'semantics':'missing_resolution','reason':'region_outside_stored_support','data':None}
  dtype=np.dtype(m['dtype']);n=int(np.prod(m['shape'])) if m['shape'] else 1
  if not 0<=start<=stop<=n:return {'semantics':'missing_resolution','reason':'outside_index_coverage','data':None}
  a=start*dtype.itemsize;b=stop*dtype.itemsize;first=a//m['chunk_bytes'];last=(b+m['chunk_bytes']-1)//m['chunk_bytes'];raw=b''.join(self.block(c,m['codec']) for c in chunks[first:last]);offset=a-first*m['chunk_bytes'];array=np.frombuffer(raw[offset:offset+(b-a)],dtype=dtype).copy()
  return {'semantics':'stored_exact','data':array,'source_sha256':m['source_sha256'],'lineage':m['lineage'],'mask':m['mask'],'uncertainty':m['uncertainty'],'bytes_decompressed':len(raw),'chunks_read':last-first,'parent_entry_hash':h,'epoch_domain':m['epoch_domain'],'epoch':m['epoch'],'region':m['region']}
 def commit_checkpoint(self,name,manifest,entries,source_manifest_sha):
  if 'MANIFEST.json' not in entries:raise StoreError('SOURCE_MANIFEST_MISSING')
  raw_manifest,_=self.get(entries['MANIFEST.json'])
  if digest(raw_manifest)!=source_manifest_sha or json.loads(raw_manifest)!=manifest:raise StoreError('SOURCE_MANIFEST_BINDING')
  for file,h in manifest['files'].items():
   if file not in entries:raise StoreError('INCOMPLETE_CHECKPOINT')
   raw,_=self.get(entries[file])
   if digest(raw)!=h:raise StoreError('CHECKPOINT_SOURCE_HASH')
  parent=manifest['lineage']['parent']
  if parent==source_manifest_sha:raise StoreError('LINEAGE_CYCLE')
  m={'source_manifest_sha256':source_manifest_sha,'source_manifest':manifest,'entries':entries,'native_engine_restart_tested':False,'role':'sealed_G15_research_adapter_checkpoint_not_ASPECT_native_checkpoint','epoch_domain':'regional_experimental_elapsed_years','epoch':manifest['elapsed_years'],'WORLD_HISTORY_epoch':None}
  with self.db:self.db.execute('INSERT INTO commits VALUES(?,?)',(name,json.dumps(m,sort_keys=True)))
 def recover_checkpoint(self,name,target):
  row=self.db.execute('SELECT meta FROM commits WHERE id=?',(name,)).fetchone()
  if row is None:raise StoreError('UNCOMMITTED_CHECKPOINT')
  m=json.loads(row[0]);target=Path(target);target.mkdir(exist_ok=False)
  # Recover to staging; successful verification creates the only completion marker.
  for filename,id in m['entries'].items():
   if Path(filename).name!=filename or filename in ['.','..','RECOVERY_COMPLETE.json']:raise StoreError('CHECKPOINT_PATH')
   raw,_=self.get(id);(target/filename).write_bytes(raw)
  for filename,h in m['source_manifest']['files'].items():
   if digest((target/filename).read_bytes())!=h:raise StoreError('RECOVERY_HASH')
  (target/'RECOVERY_COMPLETE.json').write_text(json.dumps({'commit':name,'source_manifest_sha256':m['source_manifest_sha256'],'native_restart_executed':False}))
  return m
 def stats(self):
  raw,packed=self.db.execute('SELECT coalesce(sum(raw),0),coalesce(sum(compressed),0) FROM objects').fetchone();logical=sum(json.loads(x[0])['bytes'] for x in self.db.execute('SELECT meta FROM entries'));return {'logical_bytes':logical,'unique_chunk_raw_bytes':raw,'compressed_chunk_bytes':packed,'compression_ratio_unique':raw/packed if packed else None,'deduplication_ratio':logical/raw if raw else None,'total_store_bytes':sum(p.stat().st_size for p in self.path.rglob('*') if p.is_file())}
def derived_linear(x,y,xq,known,parents,uncertainty=None,materials=None):
 if not parents:raise StoreError('MISSING_LINEAGE')
 if xq<x[0] or xq>x[-1]:return {'semantics':'missing_resolution','value':None}
 j=int(np.searchsorted(x,xq));j=min(max(j,1),len(x)-1)
 if materials is not None and materials[j-1]!=materials[j]:return {'semantics':'missing_resolution','value':None,'reason':'material_interface_no_interpolation_authority'}
 if not known[j-1] or not known[j]:return {'semantics':'missing_resolution','value':None,'mask':False}
 value=float(np.interp(xq,x,y));return {'semantics':'derived_refinement','value':value,'parents':parents,'algorithm':'piecewise_linear_interpolation_of_stored_samples','physical_resolution_gain':False,'mask':True,'uncertainty':uncertainty,'uncertainty_inference':'unknown remains unknown; no fabricated error reduction'}

def validate_lineage(graph):
 seen=set();active=set()
 def visit(node):
  if node in active:raise StoreError('LINEAGE_CYCLE')
  if node in seen:return
  active.add(node)
  for parent in graph.get(node,[]):visit(parent)
  active.remove(node);seen.add(node)
 for node in graph:visit(node)
 return True
