"""HCH1. Isolated, numeric, regenerable. Schema does not authorize production."""
import os,math,json,sqlite3,struct,zlib,sys
import numpy as np
from pathlib import Path
from codec import digest,encode,decode
from pack import MODES,fp80
LIMIT=4*1024**2
MAX=512*1024**2
SCHEMA='HCH1'
def require(ok):
 if not ok:raise ValueError('HCH invariant')
def js(x):return json.dumps(x,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
def canonical(a):
 fp80();a=np.asarray(a);raw=a.tobytes()
 if a.dtype.str=='<f16':
  v=np.frombuffer(raw,'u1').reshape(-1,16).copy();v[:,10:]=0;return v.tobytes()
 return raw
def size(dtype,shape):
 require(dtype in ('<f8','<f16','<i8','<i4','|u1','|i1','<u8','<u4') and len(shape)<=6 and all(type(n)==int and 0<n<=MAX for n in shape))
 n=math.prod(shape)*np.dtype(dtype).itemsize;require(n<=MAX);return n
def segment(rows):
 data=bytearray(b'HCH1');previous=bytes(32)
 for i,row in enumerate(rows):
  b=js([i,previous.hex(),row]);previous=bytes.fromhex(digest(b))
  data.extend(struct.pack('>II',len(b),zlib.crc32(b))+previous+b)
 return bytes(data)+b'END!'+previous
def verify(data,pin):
 require(data[:4]==b'HCH1' and digest(data)==pin and data[-36:-32]==b'END!')
 tail=len(data)-36;i=4;rows=[];p=bytes(32)
 while i<tail:
  require(i+40<=tail)
  n,c=struct.unpack_from('>II',data,i);require(0<n<=MAX and i+40+n<=tail)
  b=data[i+40:i+40+n];h=data[i+8:i+40];require(digest(b)==h.hex() and zlib.crc32(b)==c)
  seq,prev,row=json.loads(b);require(seq==len(rows) and prev==p.hex())
  rows.append(row);p=h;i+=40+n
 require(i==tail and data[-32:]==p);return rows
def stamp(k,domain,n,w,parent,depth,kind,payload):
 return digest(js([k,domain,n,w,parent,depth,kind,digest(payload)]))
class History:
 def __init__(self,path,create=False,mesh='fixture'):
  fp80();self.mesh=mesh
  path=Path(path).resolve()
  if create:
   path.touch(exist_ok=False)
   self.sql=sqlite3.connect(path)
   self.sql.executescript('''pragma synchronous=FULL;
    create table identity(schema text,mesh text);
    create table objects(id text primary key,domain text,n integer,w integer,parent text,depth integer,kind text,payload blob,seal text);
    create index parents on objects(parent);
    create table frames(i integer primary key,header blob,sha text);''')
   with self.sql:self.sql.execute('insert into identity values(?,?)',(SCHEMA,mesh))
  else:self.sql=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
  self.sql.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,32*1024**2)
  require(self.sql.execute('select * from identity').fetchall()==[(SCHEMA,mesh)])
 def store(self,x,w,domain,parent=None,level=1,kind='shuffle'):
  require(0<len(x)<=LIMIT and w in (1,4,8,16) and len(x)%w==0)
  key=digest(js([SCHEMA,self.mesh,domain,w])+x)
  if self.sql.execute('select 1 from objects where id=?',(key,)).fetchone():return key
  depth=0;buf=encode(x,w,kind,level);ref=None
  if parent:
   row=self.sql.execute('select depth,n,w,domain from objects where id=?',(parent,)).fetchone()
   require(row and row[1:]==(len(x),w,domain))
   if row[0]<8 and self.sql.execute('select count(*) from objects where parent=?',(parent,)).fetchone()[0]<16:
    delta=encode(x,w,'xor_shuffle',level,self.block(parent))
    if len(delta)+64<len(buf):kind,buf,ref,depth='xor_shuffle',delta,parent,row[0]+1
  args=(key,domain,len(x),w,ref,depth,kind,buf)
  self.sql.execute('insert into objects values(?,?,?,?,?,?,?,?,?)',(*args,stamp(*args)))
  return key
 def block(self,key,seen=(),check=None):
  require(key not in seen and len(seen)<=8)
  row=self.sql.execute('select * from objects where id=?',(key,)).fetchone();require(row)
  k,d,n,w,p,h,kind,y,s=row
  require(stamp(*row[:-1])==s and 0<n<=LIMIT and 0<=h<=8 and (check is None or check==(d,n,w,h)))
  require(kind in ('raw','shuffle','xor_shuffle','bitshuffle') and bool(p)==(kind=='xor_shuffle')==bool(h))
  x=decode(y,n,w,kind,self.block(p,seen+(key,),(d,n,w,h-1)) if p else None)
  require(len(x)==n and digest(js([SCHEMA,self.mesh,d,w])+x)==key)
  return x
 def publish(self,i,cp,fields):
  require(self.sql.in_transaction and type(i)==int and set(fields)==set(MODES) and all(fields.values()))
  b=js([SCHEMA,self.mesh,i,cp,fields]);self.sql.execute('insert into frames values(?,?,?)',(i,b,digest(b)))
  return digest(b)
 def frame(self,i,cp,pin):
  row=self.sql.execute('select header,sha from frames where i=?',(i,)).fetchone()
  require(row and digest(row[0])==row[1]==pin)
  x=json.loads(row[0]);require(x[:4]==[SCHEMA,self.mesh,i,cp] and set(x[4])==set(MODES));return x[4]
 def field(self,meta,block=None):
  dtype,shape,keys=meta;n=size(dtype,shape);require(0<len(keys)<=1024)
  if block is not None:
   require(type(block)==int and 0<=block<len(keys));return np.frombuffer(self.block(keys[block]),dtype)
  parts=[];total=0
  for k in keys:
   b=self.block(k);total+=len(b);require(total<=n);parts.append(b)
  require(total==n);return np.frombuffer(b''.join(parts),dtype).reshape(shape)
