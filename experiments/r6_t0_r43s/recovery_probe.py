"""Archive crash, corruption, branch and selective read fixtures."""
from pathlib import Path
import os,sys,subprocess
import numpy as np
from causal_archive import CausalArchive
from historical_provider import HistoricalProvider,HistoricalRequest
from codec import digest
from run_r41 import write
def main(root,out):
    a=CausalArchive(root,max_depth=2)
    try:CausalArchive(root,max_depth=2)
    except RuntimeError:writer_exclusion=True
    else:writer_exclusion=False
    assert writer_exclusion
    raw=np.arange(4096,dtype=np.float64).tobytes();candidates=(("raw",1),("shuffle",6),("xor_shuffle",6))
    with a.db:
        key,_=a.put(raw,8,candidates)
        meta={"stress":{"dtype":"<f8","shape":[4096],"chunks":[{"sha256":key,"bytes":len(raw)}]}}
        m=a.publish(("history-a","branch-a","nominal","1",1.),meta,"checkpoint-a",None)
        a.publish(("history-b","branch-b","nominal","1",1.),meta,"checkpoint-b",None)
    assert a.db.execute("select count(*) from objects").fetchone()[0]==1
    assert a.query("history-a","branch-a","nominal",1.)["checkpoint"]=="checkpoint-a"
    assert a.query("history-b","branch-b","nominal",1.)["checkpoint"]=="checkpoint-b"
    expected=np.frombuffer(raw,dtype=np.float64)[[1,8,4095]]
    provider=HistoricalProvider(root)
    assert np.array_equal(provider.query(HistoricalRequest("history-a","branch-a","nominal",1.,"stress",(1,8,4095)))["values"],expected)
    assert provider.query(HistoricalRequest("history-a","branch-a","nominal",2.,"stress"))["authority"]=="UNKNOWN"
    a.close();provider.archive.close()
    # Deliberately crash a separate writer after writing an object and before
    # committing its catalog transaction. All paths are isolated fixtures.
    script="from causal_archive import CausalArchive; import os,sys; a=CausalArchive(sys.argv[1]); a.db.execute('BEGIN'); a.put(b'crash-witness'*4096,1,((('raw'),1),)); os._exit(73)"
    result=subprocess.run([sys.executable,"-c",script,str(root)])
    assert result.returncode==73
    a=CausalArchive(root,max_depth=2)
    inventory=a.recovery_inventory();assert len(inventory["unreachable_objects"])==1 and not inventory["missing_committed"]
    a.quarantine_uncommitted();assert not any(a.recovery_inventory().values())
    path=a.object_path(key);packed=path.read_bytes();path.write_bytes(packed[:-1])
    try:a.read_block(key)
    except ValueError:corruption=True
    else:corruption=False
    assert corruption
    path.write_bytes(packed);assert a.read_block(key)==raw
    # The immutable committed catalog is still complete after recovery.
    assert not any(a.recovery_inventory().values())
    write(out,{"verdict":"PASS","crash_return_code":result.returncode,"orphan_quarantined":True,"corruption_detected":corruption,"committed_state_recovered":True,"cross_history_dedup":True,"exclusive_writer":writer_exclusion,"selective_query_exact":True,"unknown_unmaterialized_time":True,"fixture_only":True})
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
