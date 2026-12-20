"""Synthetic safety checks only. Physical parity is tested by migrate and replay."""
import numpy as np
import pytest
from pack import Pack,split,merge,MODES

def test_bits():
    special=np.array([-0.,0.,np.inf,-np.inf,np.nan],dtype=np.longdouble).tobytes()
    raw=special+np.random.default_rng(45).bytes(16*5000)
    assert merge(split(raw),len(raw))==raw

def test_lease_and_loss(tmp_path):
    a=Pack(tmp_path,False)
    with pytest.raises(RuntimeError):Pack(tmp_path,False)
    with a.db:
        a.db.execute('begin immediate')
        key,_=a.store(bytes(32000),16)
    a.db.execute("update payloads set data=x'00' where digest=?",(key,))
    with pytest.raises(ValueError):a.read_block(key)
    a.db.rollback()
    assert a.read_block(key)==bytes(32000)
    a.close()

def test_incomplete(tmp_path):
    a=Pack(tmp_path,False)
    with pytest.raises(ValueError):
        with a.db:
            a.db.execute('begin immediate')
            key,_=a.store(bytes(32),16)
            a.publish(('h','b','nominal','0',0),{},'cp',None)
            a.mark('cp',{'nominal':key})
    with pytest.raises(KeyError):a.query('h','b','nominal',0)
    assert a.recovery_inventory()['unreachable_manifests']
    a.quarantine_uncommitted()
    assert not any(a.recovery_inventory().values())
    a.close()

def test_bounded_parent(tmp_path):
    a=Pack(tmp_path,False)
    buf=np.random.default_rng(0).bytes(32768)
    with a.db:
        a.db.execute('begin immediate')
        k,_=a.store(buf,16)
        child,_=a.store(b'x'+buf[1:],16,k)
        other,_=a.store(b'y'+buf[1:],16,child)
        assert a.info(child)['depth']==1 and not a.info(other)['depth']
        a.db.execute('update objects set parent=digest where digest=?',(child,))
        with pytest.raises(ValueError):a.read_block(child)
    a.close()
