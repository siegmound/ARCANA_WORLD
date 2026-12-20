import os,sqlite3,pytest,subprocess,sys
import numpy as np
from hch import *
def test_fp():
 a=np.array([0.,-0.,np.inf,-np.inf,np.nan],dtype=np.longdouble)
 raw=a.tobytes();b=canonical(a)
 assert b!=bytes(len(b)) and b[16:26]!=b[:10]
 for i in range(0,len(b),16):assert b[i:i+10]==raw[i:i+10] and b[i+10:i+16]==bytes(6)
def test_log():
 s=segment([{'t':0},{'t':1}]);assert verify(s,digest(s))==[{'t':0},{'t':1}]
 for bad in (s[:-1],bytes([s[0]^1])+s[1:],s+s,s[::-1]):
  with pytest.raises(ValueError):verify(bad,digest(s))
  with pytest.raises(ValueError):verify(bad,digest(bad))
def test_shape():
 for dtype,shape in [('O',[1]),('<f8',[-1]),('<f8',[2**40]),('<f8',[2,0])]:
  with pytest.raises(ValueError):size(dtype,shape)
def test_atomic(tmp_path):
 path=tmp_path/'db';db=History(path,True)
 with pytest.raises(Exception):db.publish(0,'wrong',{})
 assert db.sql.execute('select count(*) from frames').fetchone()==(0,)
 subprocess.run([sys.executable,'-c',f'import sqlite3,os;c=sqlite3.connect("{path}");c.execute("delete from identity");os._exit(9)'],check=False)
 assert db.sql.execute('select count(*) from identity').fetchone()==(1,)
def test_cas(tmp_path):
 db=History(tmp_path/'db',True)
 x=bytes(range(256))*256
 a=db.store(x,1,'t',None,1)
 assert db.block(a)==x and db.store(x,1,'t',None,1)==a and db.store(x,1,'s',None,1)!=a
 b=db.store(x[:-1]+b'0',1,'t',a,1)
 assert db.block(b)==x[:-1]+b'0'
 for change in ['parent=id','parent="missing"','payload=X\'00\'','n=9000000000','domain="bad"']:
  db.sql.execute('savepoint test')
  db.sql.execute('update objects set '+change+' where id=?',(b,))
  with pytest.raises(Exception):db.block(b)
  db.sql.execute('rollback to test')
def test_atomic_marker_and_spoof(tmp_path):
 path=tmp_path/'history';db=History(path,True)
 with db.sql:
  db.sql.execute('begin immediate')
  k=db.store(b'0123',1,'flags')
  f={m:{'a':['|u1',[4],[k]]} for m in MODES}
  pin=db.publish(0,{'clock':1},f)
 assert db.frame(0,{'clock':1},pin)==f
 with pytest.raises(ValueError):db.frame(0,{'clock':2},pin)
 with pytest.raises(ValueError):db.frame(0,{'clock':1},'x')
 with pytest.raises(ValueError):History(path,False,'wrong')
 with pytest.raises(ValueError):db.field(['|u1',[3],[k]])
 with pytest.raises(ValueError):db.field(['|u1',[4],[k]],-1)
 other=History(path)
 with pytest.raises(sqlite3.OperationalError):other.sql.execute('delete from frames')
 db.sql.execute('update frames set header=X\'01\'')
 with pytest.raises(ValueError):db.frame(0,{'clock':1},pin)
def test_kill_writer_with_payload(tmp_path):
 path=tmp_path/'db';db=History(path,True)
 proc=subprocess.run([sys.executable,'-c',f'import sqlite3,os;c=sqlite3.connect("{path}");c.execute("insert into frames values(2,?,?)",(bytes(8000000),"bad"));os._exit(9)'])
 assert proc.returncode==9
 assert db.sql.execute('select * from frames').fetchall()==[]
 assert db.sql.execute('pragma integrity_check').fetchone()==('ok',)
def test_cycle_and_foreign_domain(tmp_path):
 db=History(tmp_path/'db',True)
 x=np.random.default_rng(42).bytes(65536)
 k=db.store(x,1,'energy')
 with pytest.raises(ValueError):db.store(x[:-1]+b'0',1,'heat',k)
 with pytest.raises(ValueError):db.block(k,(k,))
 with pytest.raises(ValueError):db.block(k,tuple(range(9)))
def test_nested_roundtrip(tmp_path):
 db=History(tmp_path/'db',True);x=bytearray(np.random.default_rng(11).bytes(65536));key=None
 for i in range(19):
  x[i]^=7;key=db.store(bytes(x),1,'t',key)
  assert db.block(key)==bytes(x)
  assert db.sql.execute('select depth from objects where id=?',(key,)).fetchone()[0]==i%9
