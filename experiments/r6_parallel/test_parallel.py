from local import Executor, Task, topology
from setup import Path
from history import Coordinator, prepare
from g48_sparse import action, make_mesh, reduced, item
from history_r2 import digest
import os
import time
import pytest
import numpy as np
from scipy import sparse as sp


def double(value):
    return value*2


def kill(_):
    os._exit(42)


def slow(_):
    time.sleep(2)


def test_order_affinity_and_budget():
    tasks=[Task(("double",i),i) for i in range(6)]
    with Executor(double,2,6) as ex:
        assert list(ex.map(tasks))==[(task.id,task.payload*2) for task in tasks]
        assert ex.budget.remaining.value==0
        assert len({node_cpu[1] for node_cpu in ex.cores})==2
        with pytest.raises(RuntimeError,match="TASK_BUDGET"):
            list(ex.map([Task(("extra",),0)]))


def test_duplicate():
    check=Task(("repeat",),1)
    with Executor(double,1,10,serial=True) as ex:
        with pytest.raises(ValueError,match="DUPLICATE_TASK_ID"):
            list(ex.map([check,check]))


def test_worker_loss():
    with pytest.raises(RuntimeError,match="WORKER_LOST"):
        with Executor(kill,1,1,seconds=8) as ex:
            list(ex.map([Task(("loss",),0)]))


def test_worker_timeout():
    with pytest.raises(TimeoutError,match="EXECUTOR_DEADLINE"):
        with Executor(slow,1,1,seconds=.5) as ex:
            pids=ex.pids[:]
            list(ex.map([Task(("time",),0)]))
    assert all(not Path(f"/proc/{pid}").exists() for pid in pids)


def test_catalog_atomicity(tmp_path):
    archive=Coordinator(tmp_path/"archive")
    root=tmp_path/"source"
    root.mkdir()
    raw=b"test checkpoint"*30000
    (root/"state").write_bytes(raw)
    manifest=dict(files={"state":{"sha":digest(raw)}},parents=[])
    both=[("a",root,manifest),("b",root,{**manifest,"parents":["a"]})]
    with Executor(prepare,2,20) as ex:
        assert archive.ingest(ex,both,"lzma3")==4
        assert archive.ingest(ex,both,"lzma3")==4
    assert len(list((archive.path/"chunks").iterdir()))==2
    archive.restore("b",tmp_path/"restored")
    assert (tmp_path/"restored"/"state").read_bytes()==raw
    with pytest.raises(ValueError,match="PARENT_MISSING"):
        archive.publish_many({"c":manifest,"d":{**manifest,"parents":["missing"]}})
    assert archive.db.execute("SELECT count(*) FROM states").fetchone()[0]==2
    with pytest.raises(ValueError,match="CHECKPOINT_CONFLICT"):
        archive.publish_many({"a":{**manifest,"parents":["b"]}})


def test_sparse_action():
    cells=make_mesh(13)
    with Executor(item,2,39) as ex:
        d=reduced(cells,8,ex)
    J=sp.vstack((d["B"],d["Dc"]))
    K=sp.bmat([[d["A"],J.T],[J,None]],format="csr")
    u=np.sin(np.arange(K.shape[0])+.73)
    assert np.linalg.norm(action(d,u)-K@u)/np.linalg.norm(K@u)<=1e-10
    assert len(d["hanging"])>0
    assert np.max(abs(d["Lift"].sum(axis=1).A-1))<=1e-10


def test_bounded_queue():
    generated=[]
    with Executor(double,2,10) as ex:
        def stream():
            for i in range(10):
                generated.append(i)
                yield Task(("window",i),i)
        outputs=ex.map(stream())
        assert next(outputs)[1]==0
        assert len(generated)==4
        assert [v for _,v in outputs]==list(range(2,20,2))


def test_concurrent_catalog_requests(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    path=tmp_path/"archive"
    Coordinator(path).db.close()
    barrier=Barrier(2)
    raw=b"shared checkpoint data"
    raw_digest=digest(raw)
    import zlib
    def publish(key):
        store=Coordinator(path)
        barrier.wait(timeout=5)
        ref=[raw_digest,"zlib6",len(raw)]
        store.install(ref,zlib.compress(raw,6))
        store.publish_many({key:dict(parents=[],files={"x":dict(sha=raw_digest,chunks=[ref])})})
        store.db.close()
    with ThreadPoolExecutor(max_workers=2) as threads:
        list(threads.map(publish,["left","right"]))
    store=Coordinator(path)
    assert len(list((path/"chunks").iterdir()))==1
    assert store.db.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
    for key in ("left","right"):
        dest=tmp_path/key
        store.restore(key,dest)
        assert (dest/"x").read_bytes()==raw
