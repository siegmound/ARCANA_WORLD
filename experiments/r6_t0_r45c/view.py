"""Start isolated read-only Viewer children only on unused loopback ports."""
import subprocess,time,urllib.request as url,struct,json,hashlib,socket
import numpy as np
before={}
for app,port in [('R43V',4180),('R44_READY',4182)]:
 with socket.socket() as sock:assert sock.connect_ex(('127.0.0.1',port))!=0
 p=subprocess.Popen(['bash',f'../ARCANA_Viewer_{app}/native_validation/start_native.sh'],stdout=subprocess.DEVNULL)
 def get(path):
  with url.urlopen(f'http://127.0.0.1:{port}/api/v1/'+path,timeout=120) as r:return r.read(),r.headers
 try:
  for i in range(120):
   assert p.poll() is None
   try:c=json.loads(get('catalog')[0]);break
   except OSError:time.sleep(1)
  else:raise TimeoutError()
  rows=c['checkpoints'];assert len(rows)>=105 and not c['errors']
  mesh,h=get('mesh');assert hashlib.sha256(mesh).hexdigest()==h['X-Arcana-Content-SHA256']
  for stage in ['R40','R41','R42']:
   cp=[r['checkpoint_id'] for r in rows if r['stage']==stage][-1]
   for m in ['nominal','lower_viscosity','upper_viscosity']:
    data,h=get(f'frame?checkpoint={cp}&mode={m}&field=sea_relative')
    assert hashlib.sha256(data).hexdigest()==h['X-Arcana-Content-SHA256']
    n=struct.unpack_from('<I',data)[0];meta=json.loads(data[4:4+n]);assert meta['checkpoint_id']==cp
    digest=hashlib.sha256(data[4+n:]).hexdigest()
    assert before.setdefault((cp,m),digest)==digest
    print(app,len(rows),stage,m,cp,digest,flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
