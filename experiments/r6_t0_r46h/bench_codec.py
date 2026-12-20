"""Stratified bounded coupon. Train on R44 prefix, hold out suffix and R42."""
from migrate import *
from inventory import read,put
from hch import *
from codec import xor
from msrs import load_original
def sample(a):
 a=np.asarray(a);w=a.itemsize
 v=a.reshape(-1)
 if len(v)>4096:v=v[np.linspace(0,len(v)-1,4096,dtype=int)]
 return canonical(v),w,a.dtype.str
def bench(tag,x,prev,nom):
 for name,v in x.items():
  b,w,d=sample(v);train=tag.startswith('train')
  tests=[('raw',None),('shuffle',None),('bitshuffle',None)]
  if len(b)>w:tests.append(('spatial',bytes(w)+b[:-w]))
  for k,ref in [('temporal',prev),('mode',nom)]:
   if name in ref:
    a=ref[name]
    if a[1:]==(w,d) and len(a[0])==len(b):tests.append((k,a[0]))
  for kind,ref in tests:
   for level in (1,6,19):
    t=time.perf_counter()
    if ref is not None:
     z=encode(b,w,'xor_shuffle',level,ref)
    else:z=encode(b,w,kind,level)
    t1=time.perf_counter()
    y=decode(z,len(b),w,'xor_shuffle' if ref is not None else kind,ref)
    assert y==b
    yield [tag,name,len(b),kind,level,len(z),t1-t,time.perf_counter()-t1]
def main():
 import csv
 w=CachedRestartWriter(ROOT/'archive')
 a=read(R42/'campaign/result.json')['checkpoints']
 scores={};last={}
 with (W/'codec.csv').open('x') as out:
  c=csv.writer(out);c.writerow('epoch field n codec level packed enc dec'.split())
  for i in [0,1,3,4,10,11,12,24,25,40,41,42,43,100,127,154]:
   if i==12:
    # Production choice constrained to fast codecs. Deltas compete by actual bytes per block.
    put('policy.json',{k:min(v,key=v.get) for k,v in scores.items()})
   nom={}
   for m in MODES:
    if i>=100:state=load_original(R42/'campaign/chunks',a[i-100]['payloads'][m]['manifest'])
    else:state=unpack(w,R['checkpoints'][i]['checkpoint'],m)
    fields=dict(flatten(state))
    if i<100:fields['restart_envelope']=w.query(R['checkpoints'][i]['checkpoint'],m,'restart_envelope')
    tag=('train' if i<12 else 'test' if i<100 else 'R42')+str(i)+'_'+m
    for row in bench(tag,fields,last.get(m,{}) if last.get('i'+m)==i-1 else {},nom):
     c.writerow(row)
     if i<12 and row[3] in ('raw','shuffle') and row[4]==1:
      costs=scores.setdefault(row[1],{});costs[row[3]]=costs.get(row[3],0)+row[5]
    last[m]={k:sample(v) for k,v in fields.items()};last['i'+m]=i
    if not nom:nom=last[m]
   out.flush();print(i,flush=True)
 w.close()
if __name__=='__main__':main()
