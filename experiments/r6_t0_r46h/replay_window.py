"""Offline R44 replay. No production writer, no state re-injection."""
import time
started=time.monotonic()
from migrate import *
from run_r41 import step_twice,MODES as factors
from run_r44 import validate_reports
from endpoint_projection import ProjectedCentennial
import zero_increment_endpoint as ep
from native_return import install
from extended_kernel import load as extended
from arcana_g47_archive import sha
import resource,subprocess
def read(p):return json.loads(p.read_bytes())
def init(i,mode,kind):
 if kind=='numeric':
  fp80();a=Pack(next(BASE.glob('ARCANA_R45C/fair-restore/*/msrs_v2')))
  row=a.domain_query(R['history_id'],R['branch_id'],mode,'geodynamics','SOURCE_global',0,R['checkpoints'][i]['clock_s'])
  assert row['checkpoint']==R['checkpoints'][i]['checkpoint']
  state=load(a,row['manifest'],FiniteColumns(R40/'phase_reference'));a.close()
  def norm(v):
   if isinstance(v,dict):return {k:norm(x) for k,x in v.items()}
   if isinstance(v,tuple):return tuple(map(norm,v))
   if isinstance(v,np.ndarray) and v.dtype.str=='<f16':
    u=v.copy();u.reshape(-1).view('u1').reshape(-1,16)[:,10:]=0;return u
   return v
  return norm(state)
 w=CachedRestartWriter(ROOT/'archive')
 cp=R['checkpoints'][i]['checkpoint'] if i>=0 else read(ROOT/'transfer_result.json')['source_checkpoint']
 state=unpack(w,cp,mode);w.close();return state
def clean(x):
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items() if not k.endswith('wall_s')}
 if isinstance(x,list):return list(map(clean,x))
 return x
def run(kind,mode,first,last,tag):
 assert __debug__ and -1<=first<last<44 and kind in ('raw','numeric') and (kind!='numeric' or first in SELECT)
 c=read(F/'launch_contract_v7.json');lib=R42/'return_kernel.so'
 assert sha(F/'launch_contract_v7.json')=='29605203261f4a5e825e21f257ed0413e4e39ed7c91222a65bf7dab9d5fb0bde'
 assert sha(lib)==c['native_binary_sha256'] and factors==c['mode_factors']
 assert read(ROOT/'transfer_result.json')['verdict']=='PASS_ZERO_TIME_PARENT_TRANSFER'
 assert sha(W/'oracle.jsonl')==read(W/'freeze.json')['oracle']
 oracle={x['i']:x for x in map(json.loads,(W/'oracle.jsonl').read_text().splitlines()) if x['mode']==mode}
 assert len(oracle)==44
 t=time.monotonic();state=init(first,mode,kind);io=time.monotonic()-t
 if first>=0:assert bits_state(state)==oracle[first]['fields']
 model=None;install(lib,8)
 with (W/f'{tag}-{mode}.jsonl').open('x') as out:
  for i in range(first+1,last+1):
   cpu=time.process_time();t=time.monotonic();rep=R['accepted'][i];q=R['checkpoints'][i]
   assert q['checkpoint']==oracle[i]['checkpoint']==rep['checkpoint']
   assert q['parent']==(R['checkpoints'][i-1]['checkpoint'] if i else read(ROOT/'transfer_result.json')['source_checkpoint'])
   dt=rep['dt_s'];assert dt>0 and state['clock']+dt/2+dt/2==q['clock_s']==rep['clock_s']<=R['clock_s']
   if not i or not model or i==1:
    model=(ep.ZeroIncrementProjectedCentennial if i else ProjectedCentennial)(R40/'phase_reference',R40/'prestress_volume16')
    assert model.m.columns.mesh.normalized_sha256==c['mesh_sha256']
   if i>=4:
    assert rep['operator_kind']=='STABLE_GPE_ZERO_INCREMENT_NATIVE_EXTENDED' and sha(F/'return_extended.so')==rep['native_extended_binary_sha256']
    if i==max(4,first+1):ep.reference=extended(F/'return_extended.so',8)
   elif i:assert rep['operator_kind']=='STABLE_GPE_ZERO_INCREMENT_ENDPOINT'
   t1=time.monotonic()
   state,reports=step_twice(model,state,dt,factors[mode])
   t2=time.monotonic()
   validate_reports(reports)
   got=bits_state(state);expected=oracle[i]['fields']
   misses=[k for k in set(got)|set(expected) if got.get(k)!=expected.get(k)]
   record=dict(i=i,checkpoint=q['checkpoint'],mode=mode,kind=kind,clock=state['clock'].hex(),misses=misses,dt_y=dt/31557600,report_equal=clean(reports)==clean(rep['branches'][mode]),affinity=sorted(os.sched_getaffinity(0)),setup=t-started if i==first+1 else 0,read=io if i==first+1 else 0,model=t1-t,solver=t2-t1,verify=time.monotonic()-t2,cpu=time.process_time()-cpu,rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024,wall=time.monotonic()-t,total=time.monotonic()-started)
   print(json.dumps(record),file=out,flush=True)
   assert not misses and record['clock']==oracle[i]['clock'],record
def launch(kind,first,last,tag,offset):
 assert offset in (0,24,48) and ((W/'isolated.pass').exists() or (tag=='control'+str(first) and first in (-1,0,3,24,42) and last==first+1))
 freeze=read(W/'freeze.json')
 assert sha(Path(__file__))==freeze['replay']
 jobs=[]
 try:
  for j,m in enumerate(MODES):
   core=offset+8*j
   with (W/f'{tag}-{m}.log').open('x') as log:
    jobs.append(subprocess.Popen(['taskset','-c',f'{core}-{core+7}',sys.executable,__file__,'worker',kind,m,str(first),str(last),tag],stdout=log,stderr=subprocess.STDOUT))
  while any(p.poll() is None for p in jobs):
   assert all(p.poll() in (None,0) for p in jobs)
   mem=json.loads((W/'resources.jsonl').read_text().splitlines()[-1])
   assert time.time()-mem['t']<180 and mem['pss']<430e9 and mem['scratch']<50e9 and time.monotonic()-started<14340
   time.sleep(2)
  assert all(p.wait()==0 for p in jobs)
  (W/(tag+'-pass.json')).write_text(json.dumps(dict(wall=time.monotonic()-started,first=first,last=last,kind=kind,physical_advances=0)))
 finally:
  for p in jobs:
   if p.poll() is None:p.terminate()
if __name__=='__main__':
 op=sys.argv[1]
 if op=='worker':run(sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6])
 elif op=='launch':launch(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],int(sys.argv[6]))
 else:raise ValueError(op)
