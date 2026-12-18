"""Lossless indexed content-addressed checkpoint chunks using libzstd."""
from pathlib import Path
import ctypes
import hashlib
import json
import os
import sqlite3
import time
import numpy as np

CHUNK_BYTES=8*1024*1024
lib=ctypes.CDLL("libzstd.so.1")
lib.ZSTD_compressBound.argtypes=[ctypes.c_size_t];lib.ZSTD_compressBound.restype=ctypes.c_size_t
lib.ZSTD_compress.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int];lib.ZSTD_compress.restype=ctypes.c_size_t
lib.ZSTD_decompress.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t];lib.ZSTD_decompress.restype=ctypes.c_size_t
lib.ZSTD_isError.argtypes=[ctypes.c_size_t];lib.ZSTD_isError.restype=ctypes.c_uint
def sha(data):return hashlib.sha256(data).hexdigest()
def compress(data):
    buf=ctypes.create_string_buffer(lib.ZSTD_compressBound(len(data)))
    n=lib.ZSTD_compress(buf,len(buf),data,len(data),1)
    if lib.ZSTD_isError(n):raise ValueError("zstd compress")
    return buf.raw[:n]
def decompress(data,size):
    buf=ctypes.create_string_buffer(size)
    n=lib.ZSTD_decompress(buf,size,data,len(data))
    if lib.ZSTD_isError(n) or n!=size:raise ValueError("zstd decompress")
    return buf.raw[:n]
def encode(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
def flatten(state):
    for k,v in sorted(state.items()):
        if k!="geo":yield k,v
        else:
            for j,a in sorted(v.items()):
                if isinstance(a,tuple):
                    for i,b in enumerate(a):yield f"geo/{j}/{i}",b
                else:yield f"geo/{j}",a
class ChunkStore:
    def __init__(self,root):
        self.root=Path(root);self.objects=self.root/"objects";self.manifests=self.root/"manifests"
        self.objects.mkdir(parents=True,exist_ok=True);self.manifests.mkdir(exist_ok=True)
        self.db=sqlite3.connect(self.root/"index.sqlite")
        self.db.execute("create table if not exists anchors (clock real, mode text, manifest text, checkpoint text, primary key(clock,mode))")
        self.db.commit()
    def save(self,state):
        start=time.monotonic();fields={};stored=0;reused=0;logical=0
        for name,value in flatten(state):
            array=np.ascontiguousarray(value);raw=array.tobytes();logical+=len(raw);refs=[]
            for offset in range(0,len(raw),CHUNK_BYTES):
                block=raw[offset:offset+CHUNK_BYTES];key=sha(block)
                path=self.objects/key[:2]/(key+".zst")
                if path.exists():reused+=len(block)
                else:
                    path.parent.mkdir(exist_ok=True)
                    packed=compress(block);tmp=path.with_suffix(".pending");tmp.write_bytes(packed);os.replace(tmp,path);stored+=len(packed)
                refs.append({"sha256":key,"bytes":len(block)})
            fields[name]={"dtype":array.dtype.str,"shape":list(np.asarray(value).shape),"chunks":refs}
        data=encode({"schema":"ARCANA_R42_CHUNKS_1","fields":fields})
        key=sha(data);path=self.manifests/(key+".json")
        if not path.exists():path.write_bytes(data)
        return {"manifest":key,"logical_bytes":logical,"new_compressed_bytes":stored,"reused_raw_bytes":reused,"save_s":time.monotonic()-start}
    def load(self,key):
        data=(self.manifests/(key+".json")).read_bytes()
        assert sha(data)==key
        fields=json.loads(data)["fields"];state={};geo={};chemical={}
        for name,field in fields.items():
            raw=bytearray()
            for chunk in field["chunks"]:
                digest=chunk["sha256"]
                block=decompress((self.objects/digest[:2]/(digest+".zst")).read_bytes(),chunk["bytes"])
                assert sha(block)==digest
                raw.extend(block)
            array=np.frombuffer(raw,dtype=np.dtype(field["dtype"])).reshape(field["shape"])
            if name.startswith("geo/"):
                parts=name.split("/")
                if len(parts)==3:chemical[int(parts[2])]=array
                else:geo[parts[1]]=array
            else:state[name]=array
        geo["chemical"]=tuple(chemical[i] for i in sorted(chemical));state["geo"]=geo;state["clock"]=float(state["clock"])
        return state
    def add(self,clock,mode,manifest,checkpoint):
        self.db.execute("insert into anchors values (?,?,?,?)",(clock,mode,manifest,checkpoint))
    def query(self,clock,mode):
        row=self.db.execute("select manifest,checkpoint from anchors where clock=? and mode=?",(clock,mode)).fetchone()
        if row is None:raise KeyError((clock,mode))
        return self.load(row[0]),row[1]
