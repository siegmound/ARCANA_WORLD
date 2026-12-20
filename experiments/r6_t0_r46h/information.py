"""Small full-column held-out probe. Marginal models are not universal bounds."""
from materialize import *
from collections import defaultdict
from codec import xor
def score(a,b):
 x=a+.5
 p=x/x.sum(axis=-1,keepdims=True)
 return float((-np.log2(p)*b).sum()/b[0].sum())
def run():
 writer=CachedRestartWriter(ROOT/'archive',cache_bytes=640000000)
 order=order_for(FiniteColumns(R40/'phase_reference'))
 # 16 separate runs of 16 adjacent Morton faces, all depths and tensor components.
 ids=np.concatenate([order[i:i+16] for i in np.linspace(0,len(order)-16,16,dtype=int)])
 counts=defaultdict(lambda:np.zeros((2,16,256),dtype=np.int64))
 prev={};trials=[];sequence=[]
 for i,cp in enumerate(R['checkpoints']):
  if not i:continue
  nom=None
  for mode in MODES:
   stress=writer.query(cp['checkpoint'],mode,'stress')
   assert stress.shape==(64,128880,3) and stress.dtype.str=='<f16'
   x=stress.view('u1').reshape(64,-1,3,16)[:,ids,:,:].transpose(1,0,2,3).copy().reshape(16,16,64,3,16)
   def add(name,v):
    a=v.reshape(-1,16)
    counts[name][int(i>=12)]+=np.stack([np.bincount(r,minlength=256) for r in a.T])
   add('direct',x)
   add('previous_face',x[:,1:]^x[:,:-1])
   add('previous_depth',x[:,:,1:]^x[:,:,:-1])
   if nom is not None:add('nominal_xor',x^nom)
   else:nom=x
   if mode in prev:add('temporal_xor',x^prev[mode])
   prev[mode]=x
   if i>=12 and mode=='nominal':sequence.append(x[...,:10].tobytes())
  print(i,flush=True)
 for hops in [1,2,4,8]:
  records=[];start=time.monotonic()
  for i,b in enumerate(sequence):
   parent=sequence[i-1] if i%(hops+1) else None
   records.append(encode(b,10,'xor_shuffle' if parent else 'shuffle',3,parent))
  enc=time.monotonic()-start;times=[]
  for i,expected in enumerate(sequence):
   t=time.monotonic();y=None
   for j in range(i-i%(hops+1),i+1):y=decode(records[j],len(expected),10,'xor_shuffle' if y else 'shuffle',y)
   assert y==expected;times.append(time.monotonic()-t)
  trials.append(dict(hops=hops,bytes=sum(map(len,records)),encode=enc,decode_sum=sum(times),decode_max=max(times)))
 results={}
 for k,(a,b) in counts.items():
  bit=b.T.T@np.unpackbits(np.arange(256,dtype='u1')[:,None],axis=1)
  f=bit/b.sum(axis=1,keepdims=True)
  def term(p):return -p*np.log2(np.maximum(p,1e-300))
  results[k]=dict(heldout=int(b[0].sum()),significant=score(a[:10],b[:10]),padding=score(a[10:],b[10:]),empirical_byte_bits=score(b,b),bit_planes=(term(f)+term(1-f)).tolist())
 save('information.json',dict(models=results,hops=trials,split=12,alpha=.5,faces=256,depths=64))
 writer.close()
if __name__=='__main__':run()
