"""Parallel chunk workers with a single durable transactional publisher."""
from local import Executor, Task
from setup import Path, CONTRACT, metrics, save
from base import ROOT
from history_r2 import Archive, digest, sha
import cProfile
import hashlib
import itertools
import json
import os
import subprocess
import sys
import tempfile
import time
import lzma
import zlib


def prepare(payload):
    path, offset, size, codec = payload
    with path.open("rb") as source:
        source.seek(offset)
        raw = source.read(size)
    if len(raw) != size:
        raise ValueError("SHORT_CHUNK")
    checksum = digest(raw)
    packed = zlib.compress(raw, 6) if codec == "zlib6" else lzma.compress(raw, preset=3)
    return [checksum,codec,size],packed


class Coordinator(Archive):
    def install(self, ref, packed):
        checksum,codec,_ = ref
        target = self.path/"chunks"/f"{checksum}.{codec}"
        if target.exists():
            self.read(ref)
            return
        with tempfile.NamedTemporaryFile(dir=target.parent,delete=False) as handle:
            pending = Path(handle.name)
            try:
                handle.write(packed)
                handle.flush()
                os.fsync(handle.fileno())
                os.replace(pending,target)
                fd=os.open(target.parent,os.O_DIRECTORY)
                try:
                    os.fsync(fd)
                finally:
                    os.close(fd)
            finally:
                pending.unlink(missing_ok=True)

    def publish_many(self, manifests):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            old={key:json.loads(text) for key,text in self.db.execute("SELECT * FROM states")}
            for key,value in manifests.items():
                if key in old and old[key]!=value:
                    raise ValueError("CHECKPOINT_CONFLICT")
            self.validate_graph({key:value["parents"] for key,value in (old|manifests).items()})
            self.db.executemany("INSERT INTO states VALUES (?,?)",
                                ((key,json.dumps(value)) for key,value in manifests.items() if key not in old))
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def ingest(self, executor, sources, codec):
        if codec not in CONTRACT["history"]["codecs"]:
            raise ValueError("CODEC")
        plan = []
        manifests = {}
        for name,root,record in sources:
            manifests[name] = {**record, "files": {}}
            for rel,info in sorted(record["files"].items()):
                path=root/rel
                if not path.resolve(strict=True).is_relative_to(root.resolve()):
                    raise ValueError("SOURCE_PATH")
                if sha(path) != info["sha"]:
                    raise ValueError("SOURCE_HASH")
                manifests[name]["files"][rel]={"sha":info["sha"], "chunks":[]}
                plan.append((name,rel,path,path.stat().st_size))
        step=CONTRACT["history"]["chunk_bytes"]
        # Interleave different input files. The single writer publishes only complete states.
        rows=[((name,rel,off), (path,off,min(step,size-off),codec))
              for name,rel,path,size in plan for off in range(0,size,step)]
        by_state={name:[] for name in manifests}
        for key,payload in rows:
            by_state[key[0]].append((key,payload))
        work=[pair for round_ in itertools.zip_longest(*by_state.values()) for pair in round_ if pair]
        tasks=[Task(key,payload) for key,payload in work]
        for (key,_),(task_id,(ref,packed)) in zip(work,executor.map(tasks),strict=True):
            if task_id != Task(key,None).id:
                raise ValueError("CHUNK_ORDER")
            self.install(ref,packed)
            manifests[key[0]]["files"][key[1]]["chunks"].append(ref)
        for record in manifests.values():
            for file in record["files"].values():
                checksum=hashlib.sha256()
                for ref in file["chunks"]:
                    checksum.update(self.read(ref))
                if checksum.hexdigest()!=file["sha"]:
                    raise ValueError("PREPUBLICATION_HASH")
        self.publish_many(manifests)
        return len(tasks)


def sealed_sources():
    # The R3 bundle contains verified restored bytes and the metadata catalog.
    for name in ("G15_lzma3","history"):
        import sqlite3
        with sqlite3.connect((ROOT/name/"catalog").as_uri()+"?mode=ro&immutable=1",uri=True) as db:
            for key,payload in db.execute("SELECT * FROM states ORDER BY rowid"):
                record=json.loads(payload)
                if name=="history" and key!="zlib6":
                    continue
                root=ROOT/"restart"/key if name=="history" else ROOT/"recovered_g15"/"lzma3"/key
                yield (("g46-native" if name=="history" else key),root,record)


def check_fault(store,dest):
    store.db.close()
    script = """import os,sqlite3,sys
db=sqlite3.connect(sys.argv[1])
db.execute('INSERT INTO states VALUES (?,?)',('aborted','{}'))
os._exit(33)
"""
    result=subprocess.run([sys.executable,"-c",script,str(store.path/"catalog")],check=False,timeout=10)
    with Coordinator(store.path).db as db:
        return result.returncode==33 and db.execute("SELECT count(*) FROM states WHERE id='aborted'").fetchone()[0]==0


def run(dest,counts=None):
    sources=list(sealed_sources())
    baselines={}
    logical=sum((root/rel).stat().st_size for _,root,rec in sources for rel in rec["files"])
    for codec in CONTRACT["history"]["codecs"]:
        with Executor(prepare,1,1000,serial=True) as executor:
            profile=cProfile.Profile()
            store=Coordinator(dest/f"{codec}_profile_db")
            profile.runcall(store.ingest,executor,sources,codec)
            profile.dump_stats(str(dest/(codec+".prof")))
            store.db.close()
        for n in counts or CONTRACT["rank_counts"]:
            started=time.perf_counter()
            root=dest/f"{codec}_{n}_db"
            store=Coordinator(root)
            ingest_started=time.perf_counter()
            with Executor(prepare,n,1000,serial=n==1) as executor:
                count=store.ingest(executor,sources,codec)
            row=metrics(executor,ingest_started,count)
            packed=sorted((root/"chunks").iterdir())
            fingerprint=[(p.name,sha(p)) for p in packed]
            baseline,expected=baselines.setdefault(codec,(row["seconds"],fingerprint))
            for key,source,record in sources:
                out=dest/"verify"/f"{codec}_{n}"/key
                if not record["files"]:
                    continue
                store.restore(key,out)
                if any(sha(out/rel)!=info["sha"] for rel,info in record["files"].items()):
                    raise ValueError("RESTORE_HASH")
            integrity=store.db.execute("PRAGMA integrity_check").fetchone()[0]
            crash=check_fault(store,dest) if n==4 else None
            if n!=4:
                store.db.close()
            row.update(unique_chunks=len(packed),compressed_bytes=sum(p.stat().st_size for p in packed),
                       raw_bytes=logical,ingest_MiB_s=logical/2**20/row["seconds"],
                       end_to_end_s=time.perf_counter()-started,
                       speedup=baseline/row["seconds"],efficiency=baseline/row["seconds"]/n,
                       parity=fingerprint==expected and integrity=="ok",restored_exact=True,
                       uncommitted_hidden=crash)
            save(dest/f"{codec}_{n}.json",row)
            print(codec,n,row["seconds"],row["parity"],flush=True)


if __name__=="__main__":
    run(Path(sys.argv[1]), [int(x) for x in sys.argv[2].split(",")] if len(sys.argv)>2 else None)
