"""Independently verify all migrated logical bytes and lineage."""
from pathlib import Path
import json,time,sys,multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from causal_archive import CausalArchive
from codec_probe import manifest,block
from run_r41 import read,write,MODES
from historical_provider import HistoricalProvider,HistoricalRequest
import numpy as np
def check(job):
    source,root,row,mode,history,branch=job
    archive=CausalArchive(root,readonly=True);original=source/"chunks"
    q=archive.query(history,branch,mode,row["clock_s"])
    assert q["checkpoint"]==row["checkpoint"]
    a=manifest(original,row["payloads"][mode]["manifest"]);b=archive.manifest(q["manifest"])
    assert a==b
    n=0;total=0
    for name,field in a.items():
        for ref in field["chunks"]:
            actual=archive.read_block(ref["sha256"]);expected,_=block(original,ref)
            assert actual==expected;n+=1;total+=len(actual)
    archive.db.close()
    return {"checkpoint":row["checkpoint"],"mode":mode,"blocks":n,"raw_bytes":total,"exact":True}
def main(source,root,out):
    r=read(source/"result.json");start=time.monotonic()
    event_count=58+len(read(source.parent/"event_history.json")["events"])+1
    jobs=[(source,root,row,k,r["history_id"],r["branch_id"]) for row in r["checkpoints"] for k in MODES]
    with ProcessPoolExecutor(max_workers=8,mp_context=mp.get_context("fork")) as pool:rows=list(pool.map(check,jobs))
    a=CausalArchive(root,readonly=True)
    assert a.db.execute("select count(*) from anchors").fetchone()[0]==165
    assert a.db.execute("select count(*) from events").fetchone()[0]==event_count
    inventory=a.recovery_inventory();assert not any(inventory.values())
    prev=read(source/"contract_v1.json")["parent_checkpoint"]
    for row in r["checkpoints"]:
        for k in MODES:
            q=a.query(r["history_id"],r["branch_id"],k,row["clock_s"])
            assert q["parent_checkpoint"]==prev
        prev=row["checkpoint"]
    provider=HistoricalProvider(root)
    row=r["checkpoints"][-1]
    result=provider.query(HistoricalRequest(r["history_id"],r["branch_id"],"nominal",row["clock_s"],"stress",(0,100,100000)))
    original=manifest(source/"chunks",row["payloads"]["nominal"]["manifest"])["stress"]
    raw=block(source/"chunks",original["chunks"][0])[0]
    assert np.array_equal(result["values"],np.frombuffer(raw,dtype=np.float64)[[0,100,100000]])
    assert provider.query(HistoricalRequest(r["history_id"],r["branch_id"],"nominal",row["clock_s"]+1,"stress"))["authority"]=="UNKNOWN"
    write(out,{"verdict":"PASS_ALL_RAW_BYTES_AND_LINEAGE","anchors":len(rows),"blocks":sum(x["blocks"] for x in rows),"raw_bytes":sum(x["raw_bytes"] for x in rows),"historical_queries":"PASS","recovery_inventory":inventory,"elapsed_s":time.monotonic()-start,"rows":rows})
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
