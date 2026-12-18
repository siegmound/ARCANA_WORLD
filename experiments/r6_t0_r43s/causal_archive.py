"""Transactional content-addressed archive with bounded exact temporal deltas.

The raw SHA256 identifies the logical bytes independently of their encoding.
Objects and manifests are atomically installed and fsynced before the SQLite
transaction publishes an anchor. An interrupted writer may leave unreachable
files; readers never observe an incomplete committed anchor.
"""
from pathlib import Path
import json,os,sqlite3,time,fcntl
import numpy as np
from codec import digest,encode,decode

def json_bytes(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()

def sync_directory(path):
    fd=os.open(path,os.O_RDONLY)
    try:os.fsync(fd)
    finally:os.close(fd)

def durable_mkdir(path):
    if path.exists():return
    durable_mkdir(path.parent)
    path.mkdir(exist_ok=True)
    sync_directory(path.parent)

def durable_install(path,data):
    if path.exists():
        if path.read_bytes()!=data:raise ValueError("immutable object conflict")
        return
    durable_mkdir(path.parent)
    tmp=path.with_suffix(".pending")
    with tmp.open("xb") as f:
        f.write(data);f.flush();os.fsync(f.fileno())
    os.replace(tmp,path)
    sync_directory(path.parent)

class CausalArchive:
    def __init__(self,root,max_depth=4,readonly=False):
        self.root=Path(root);self.max_depth=max_depth;self.writer_lock=None
        if readonly:
            self.db=sqlite3.connect(f"file:{self.root/'catalog.sqlite'}?mode=ro",uri=True)
        else:
            durable_mkdir(self.root)
            self.writer_lock=(self.root/"writer.lock").open("a+b")
            try:fcntl.flock(self.writer_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError:
                self.writer_lock.close();raise RuntimeError("archive already has a writer")
            self.db=sqlite3.connect(self.root/"catalog.sqlite")
            self.db.execute("pragma synchronous=FULL")
            self.db.execute("pragma foreign_keys=ON")
            self.db.executescript("""
            create table if not exists objects (digest text primary key, raw_size integer not null,
                width integer not null, codec text not null, level integer not null,
                parent text references objects(digest), depth integer not null,
                packed_size integer not null, packed_sha text not null);
            create table if not exists manifests (digest text primary key, bytes integer not null);
            create table if not exists anchors (history_id text, branch_id text, mode text,
                time_key text, clock real, checkpoint text not null, manifest text not null references manifests(digest),
                parent_checkpoint text, authority text not null,
                primary key(history_id,branch_id,mode,time_key));
            create index if not exists anchor_time on anchors(history_id,branch_id,mode,clock);
            create table if not exists events (history_id text,branch_id text,sequence integer,
                clock real,kind text,payload text, primary key(history_id,branch_id,sequence));
            create table if not exists domain_anchors (history_id text, branch_id text, scenario text,
                domain text, support_id text, resolution_level integer, time_key text, clock real,
                checkpoint text not null, manifest text not null references manifests(digest),
                parent_checkpoint text, authority text not null,
                primary key(history_id,branch_id,scenario,domain,support_id,resolution_level,time_key));
            create index if not exists domain_anchor_time on domain_anchors(history_id,branch_id,scenario,domain,support_id,resolution_level,clock);

            """)
        self.db.row_factory=sqlite3.Row
        if not readonly:sync_directory(self.root)
    def close(self):
        self.db.close()
        if self.writer_lock is not None:
            self.writer_lock.close();self.writer_lock=None
    def object_path(self,key):return self.root/"objects"/key[:2]/(key+".zst")
    def manifest_path(self,key):return self.root/"manifests"/(key+".json")
    def info(self,key):
        row=self.db.execute("select * from objects where digest=?",(key,)).fetchone()
        if row is None:raise KeyError(key)
        return row
    def read_block(self,key,seen=None):
        seen=set() if seen is None else seen
        if key in seen:raise ValueError("delta cycle")
        seen.add(key)
        row=self.info(key)
        if row["depth"]>self.max_depth:raise ValueError("delta depth exceeded")
        packed=self.object_path(key).read_bytes()
        if len(packed)!=row["packed_size"] or digest(packed)!=row["packed_sha"]:raise ValueError("packed corruption")
        parent=None
        if row["parent"] is not None:
            parent_row=self.info(row["parent"])
            if row["depth"]!=parent_row["depth"]+1 or row["raw_size"]!=parent_row["raw_size"]:raise ValueError("delta metadata")
            parent=self.read_block(row["parent"],seen)
        elif row["depth"]!=0:raise ValueError("anchor metadata")
        raw=decode(packed,row["raw_size"],row["width"],row["codec"],parent)
        if digest(raw)!=key:raise ValueError("raw corruption")
        return raw
    def put(self,raw,width,candidates,parent_key=None,parent_raw=None):
        key=digest(raw);existing=self.db.execute("select digest from objects where digest=?",(key,)).fetchone()
        if existing is not None:return key,0
        options=[]
        depth=0
        if parent_key is not None:
            p=self.info(parent_key)
            if p["raw_size"]==len(raw) and p["depth"]<self.max_depth and parent_raw is not None:
                depth=p["depth"]+1
            else:parent_key=None;parent_raw=None
        for kind,level in candidates:
            if kind.startswith("xor") and parent_raw is None:continue
            packed=encode(raw,width,kind,level,parent_raw)
            options.append((len(packed),kind,level,packed))
        size,kind,level,packed=min(options,key=lambda x:x[0])
        delta=kind.startswith("xor")
        if decode(packed,len(raw),width,kind,parent_raw)!=raw:raise ValueError("encoder round-trip")
        durable_install(self.object_path(key),packed)
        self.db.execute("insert into objects values (?,?,?,?,?,?,?,?,?)",(key,len(raw),width,kind,level,parent_key if delta else None,depth if delta else 0,size,digest(packed)))
        return key,size
    def publish(self,identity,fields,checkpoint,parent_checkpoint,authority="EXACT_ACCEPTED_STATE"):
        data=json_bytes({"schema":"ARCANA_R43S_CAUSAL_MANIFEST_V1","fields":fields})
        key=digest(data);durable_install(self.manifest_path(key),data)
        self.db.execute("insert or ignore into manifests values (?,?)",(key,len(data)))
        self.db.execute("insert into anchors values (?,?,?,?,?,?,?,?,?)",(*identity,checkpoint,key,parent_checkpoint,authority))
        self.register_domain(identity,"geodynamics","SOURCE_global",0,checkpoint,key,parent_checkpoint,authority)
        return key
    def register_domain(self,identity,domain,support_id,resolution_level,checkpoint,manifest_key,parent_checkpoint,authority):
        if authority not in ("EXACT_ACCEPTED_STATE","EXACT_RECONSTRUCTED_STATE","REPLAY_DERIVED_STATE","VISUAL_INTERPOLATION","UNKNOWN"):raise ValueError("unrecognized historical authority")
        history,branch,scenario,time_key,clock=identity
        self.db.execute("insert into domain_anchors values (?,?,?,?,?,?,?,?,?,?,?,?)",(history,branch,scenario,domain,support_id,resolution_level,time_key,clock,checkpoint,manifest_key,parent_checkpoint,authority))
    def domain_query(self,history_id,branch_id,scenario,domain,support_id,resolution_level,clock,exact=True):
        op="=" if exact else "<="
        row=self.db.execute(f"select * from domain_anchors where history_id=? and branch_id=? and scenario=? and domain=? and support_id=? and resolution_level=? and clock{op}? order by clock desc limit 1",(history_id,branch_id,scenario,domain,support_id,resolution_level,clock)).fetchone()
        if row is None:raise KeyError("historical domain state")
        return dict(row)
    def manifest(self,key):
        data=self.manifest_path(key).read_bytes()
        if key!=digest(data):raise ValueError("manifest corruption")
        return json.loads(data)["fields"]
    def read_field(self,manifest_key,name,indices=None):
        field=self.manifest(manifest_key)[name]
        dtype=np.dtype(field["dtype"]);shape=tuple(field["shape"])
        layout=field.get("layout")
        back=None
        if layout is not None:
            if layout["kind"]!="face_major_morton":raise ValueError("unqualified field layout")
            order=np.frombuffer(self.read_block(layout["permutation_sha256"]),dtype=np.int64)
            if len(order)!=shape[1] or not np.array_equal(np.sort(order),np.arange(shape[1])):raise ValueError("invalid permutation")
            back=np.empty_like(order);back[order]=np.arange(len(order))
        if indices is None:
            raw=b"".join(self.read_block(ref["sha256"]) for ref in field["chunks"])
            if layout is not None:
                return np.ascontiguousarray(np.frombuffer(raw,dtype=dtype).reshape(layout["storage_shape"])[back].transpose(1,0,2))
            return np.frombuffer(raw,dtype=dtype).reshape(shape)
        # Exact selected flattened element indices, touching only required chunks.
        idx=np.asarray(indices,dtype=np.int64)
        if np.any(idx<0) or np.any(idx>=np.prod(shape,dtype=np.int64)):raise IndexError("field index")
        if back is not None:
            depth=idx//(shape[1]*shape[2]);face=(idx//shape[2])%shape[1];component=idx%shape[2]
            idx=(back[face]*shape[0]+depth)*shape[2]+component
        offsets=np.cumsum([0]+[v["bytes"] for v in field["chunks"]],dtype=np.int64)
        chunks=np.searchsorted(offsets,idx*dtype.itemsize,side="right")-1
        result=np.empty(len(idx),dtype=dtype)
        for k in np.unique(chunks):
            selected=chunks==k
            raw=self.read_block(field["chunks"][int(k)]["sha256"])
            local=(idx[selected]*dtype.itemsize-offsets[k])//dtype.itemsize
            result[selected]=np.frombuffer(raw,dtype=dtype)[local]
        return result
    def query(self,history_id,branch_id,mode,clock,exact=True):
        op="=" if exact else "<="
        row=self.db.execute(f"select * from anchors where history_id=? and branch_id=? and mode=? and clock{op}? order by clock desc limit 1",(history_id,branch_id,mode,clock)).fetchone()
        if row is None:raise KeyError("historical state")
        return dict(row)
    def recovery_inventory(self):
        objects={r[0] for r in self.db.execute("select digest from objects")}
        manifests={r[0] for r in self.db.execute("select digest from manifests")}
        missing=[x for x in objects if not self.object_path(x).is_file()]+[x for x in manifests if not self.manifest_path(x).is_file()]
        orphan_objects=[p.stem for p in (self.root/"objects").rglob("*.zst") if p.stem not in objects]
        orphan_manifests=[p.stem for p in (self.root/"manifests").glob("*.json") if p.stem not in manifests]
        return {"missing_committed":missing,"unreachable_objects":orphan_objects,"unreachable_manifests":orphan_manifests,"pending_files":[str(p.relative_to(self.root)) for p in self.root.rglob("*.pending")]}
    def quarantine_uncommitted(self):
        """Preserve unreachable files under quarantine after exclusive writer recovery."""
        inventory=self.recovery_inventory()
        if inventory["missing_committed"]:raise ValueError("committed archive damaged")
        paths=[self.object_path(x) for x in inventory["unreachable_objects"]]
        paths += [self.manifest_path(x) for x in inventory["unreachable_manifests"]]
        paths += [self.root/x for x in inventory["pending_files"]]
        for path in paths:
            target=self.root/"quarantine"/path.relative_to(self.root)
            target.parent.mkdir(parents=True,exist_ok=True)
            if target.exists():raise FileExistsError(target)
            os.replace(path,target)
        return inventory
