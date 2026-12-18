"""Scoped restart transaction tests, synthetic arrays only."""
import sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[1]
for folder in ("r6_t0_r44","r6_t0_r43s","r6_t0_r42"):
    sys.path.insert(0,str(ROOT/"experiments"/folder))
from restart_writer import RestartWriter,MODES

IDENTITY=("history","branch",1.0)
CHECKPOINT="checkpoint"
PARENT="parent"

def fields():
    return {mode:{"clock":1.0,"u":np.arange(12,dtype=np.float64),"geo":{"mass":np.array([3,5],dtype=np.longdouble)}} for mode in MODES}

def envelope():
    return {"mesh_sha256":"mesh","operator_sha256":"operator","forcing":{},"event_state":{},"controller":{},"authority":"SYNTHETIC"}

def history(refs):
    return SimpleNamespace(checkpoints=lambda:[SimpleNamespace(checkpoint_id=CHECKPOINT,parent_checkpoint_id=PARENT,time_key="1.0",history_id="history",branch_id="branch",restart_compatibility={"payloads_sha256":refs})])

def test_private_prepare_publish_and_recovery(tmp_path):
    writer=RestartWriter(tmp_path)
    prepared=writer.prepare(IDENTITY,PARENT,fields(),envelope())
    with pytest.raises(KeyError):writer.query(CHECKPOINT,"nominal","u")
    # Simulate interruption after the object transaction.
    writer.close()
    writer=RestartWriter(tmp_path)
    duplicate=writer.prepare(IDENTITY,PARENT,fields(),envelope())
    assert duplicate==prepared
    refs=writer.publish(IDENTITY,CHECKPOINT,PARENT,duplicate)
    with pytest.raises(KeyError):writer.query(CHECKPOINT,"nominal","u")
    with pytest.raises(ValueError):writer.reconcile(IDENTITY,CHECKPOINT,PARENT,refs,SimpleNamespace(checkpoints=lambda:[]),{})
    writer.close()
    # Simulate interruption after archive publication and then after history commit.
    writer=RestartWriter(tmp_path)
    with pytest.raises(KeyError):writer.query(CHECKPOINT,"nominal","u")
    writer.reconcile(IDENTITY,CHECKPOINT,PARENT,refs,history(refs),{"kind":"SYNTHETIC"})
    writer.close()
    reader=RestartWriter(tmp_path,readonly=True)
    for mode in MODES:
        assert reader.query(CHECKPOINT,mode,"u").tobytes()==fields()[mode]["u"].tobytes()
    reader.close()

def test_reject_incomplete_bundle_and_second_writer(tmp_path):
    writer=RestartWriter(tmp_path)
    with pytest.raises(RuntimeError):RestartWriter(tmp_path)
    with pytest.raises(ValueError):writer.prepare(IDENTITY,PARENT,{"nominal":fields()["nominal"]},envelope())
    with pytest.raises(ValueError):writer.prepare(IDENTITY,PARENT,fields(),{})
    writer.close()

def test_corrupt_field_fails_closed(tmp_path):
    writer=RestartWriter(tmp_path)
    refs=writer.stage(IDENTITY,CHECKPOINT,PARENT,fields(),envelope())
    writer.reconcile(IDENTITY,CHECKPOINT,PARENT,refs,history(refs),{"kind":"SYNTHETIC"})
    digest=writer.archive.manifest(refs["nominal"])["u"]["chunks"][0]["sha256"]
    path=writer.archive.object_path(digest)
    path.write_bytes(b"corrupt")
    with pytest.raises(ValueError):writer.query(CHECKPOINT,"nominal","u")
    writer.close()
