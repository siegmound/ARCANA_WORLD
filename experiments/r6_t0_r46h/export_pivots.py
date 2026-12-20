"""Portable subset of numeric Morton comparator, with full reference closure."""
from comparator import *
from optimizer import mandatory
def verify_pack(dest,indices,oracle,records):
 a=Pack(dest);columns=FiniteColumns(R40/'phase_reference')
 assert not any(a.recovery_inventory().values())
 for i in indices:
  cp=checkpoint(i)
  for m in MODES:
   row=a.domain_query(R['history_id'],R['branch_id'],m,'geodynamics','SOURCE_global',0,cp['clock_s'])
   k=row['manifest'];assert row['checkpoint']==cp['checkpoint'] and k==records[i]['refs'][m]
   state=read_state(a,k,columns);assert bits_state(state)==oracle[i,m]
   env=a.read_field(k,'restart_envelope').tobytes()
   assert json.loads(env)['controller']['clock_s']==state['clock']
 a.close()
def export(indices,dest):
 assert indices==sorted(set(indices)) and 0 in indices and 43 in indices
 src=Pack(DEST);dest.mkdir();dst=Pack(dest,False)
 records=lines();seen=set()
 def copy(k):
  if k in seen:return
  row=src.db.execute('select * from objects where digest=?',(k,)).fetchone()
  assert row and row[6]<=1
  if row[5]:copy(row[5])
  dst.db.execute('insert into objects values(?,?,?,?,?,?,?,?,?)',tuple(row))
  dst.db.execute('insert into payloads values(?,?,?)',tuple(src.db.execute('select * from payloads where digest=?',(k,)).fetchone()))
  seen.add(k)
 for i in indices:
  cp=checkpoint(i);refs=records[i]['refs']
  with dst.db:
   dst.db.execute('begin immediate')
   for m,k in refs.items():
    f=src.manifest(k)
    for name,meta in f.items():
     if name=='stress':copy(meta['layout']['permutation_sha256'])
     for x in meta['chunks']:copy(x['sha256'])
    assert dst.publish((R['history_id'],R['branch_id'],m,str(cp['clock_s']),cp['clock_s']),f,cp['checkpoint'],cp['parent'],'EXACT_RECONSTRUCTED_STATE')==k
   dst.mark(cp['checkpoint'],refs)
 dst.close();src.close()
 oracle={(x['i'],x['mode']):x['fields'] for x in map(json.loads,(W/'oracle.jsonl').read_text().splitlines())}
 verify_pack(dest,indices,oracle,records)
 save('pivots.json',dict(indices=indices,objects=len(seen),allocated=sum(p.stat().st_blocks*512 for p in (dest,*dest.rglob('*'))),files={str(p.relative_to(dest)):sha(p) for p in dest.rglob('*') if p.is_file()}))
if __name__=='__main__':export(sorted(mandatory),W/'pivots')
