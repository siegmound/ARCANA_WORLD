"""Verify full query result and provenance equality on actual history."""
import sys,time,json
from pathlib import Path
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.query import HistoryQueryService
from verification_cache import CachedHistoryStore
from run_r41 import read,write
def main(root,out):
    r=read(root/"result.json")
    ref=HistoryStore(root/"history")
    cps=sorted(ref.checkpoints(),key=lambda x:float(x.time_key))
    samples=[cps[i] for i in (0,50,104,121,len(cps)-1)]
    results={};ids={}
    for name,store in (("current",ref),("cached",CachedHistoryStore(root/"history"))):
        start=time.monotonic();queries=[]
        for cp in samples:
            q=HistoryQueryService(store).state_at(history_id=r["history_id"],branch_id=r["branch_id"],domain="global_geodynamics_restart",time_key=cp.time_key)
            assert str(q.state.state_id)==str(cp.restart_state_ids[0])
            queries.append((q.status,q.state.to_dict(),q.provenance))
        results[name]={"elapsed_s":time.monotonic()-start,"queries":len(queries)}
        ids[name]=queries
    assert ids["current"]==ids["cached"]
    write(out,{"verdict":"PASS_IMMUTABLE_HISTORY_CACHE_QUERY_PARITY","results":results,"checkpoints":[str(x.checkpoint_id) for x in samples]})
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
