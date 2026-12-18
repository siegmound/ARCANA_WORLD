"""Lossless candidate migration from R42 immutable checkpoint manifests."""
from pathlib import Path
import json,time,sys,resource,sqlite3
from causal_archive import CausalArchive
from codec_probe import block,manifest,MODES,EXPECTED
from codec import digest
import numpy as np
from run_r41 import write,read
CANDIDATES=(("raw",1),("shuffle",6),("xor_shuffle",6))
def main(source,out):
    if out.exists():raise FileExistsError(out)
    resource.setrlimit(resource.RLIMIT_AS,(32*2**30,32*2**30))
    start=time.monotonic();r=read(source/"result.json")
    assert r["final_checkpoint"]==EXPECTED and len(r["checkpoints"])==55
    original=source/"chunks";archive=CausalArchive(out,max_depth=4);rows=[];parents={}
    for i,row in enumerate(r["checkpoints"]):
        if time.monotonic()-start>13200:raise TimeoutError("migration wall limit")
        if sum(p.stat().st_size for p in (out/"objects").rglob("*.zst"))>100e9:raise ValueError("migration budget")
        tick=time.monotonic()
        with archive.db:
            for mode in MODES:
                ref=row["payloads"][mode]["manifest"]
                current=manifest(original,ref);old=parents.get(mode,{})
                new_fields={};stored=0;logical=0
                for name,field in current.items():
                    width=np.dtype(field["dtype"]).itemsize
                    prior=old.get(name);compatible=prior is not None and prior["dtype"]==field["dtype"] and prior["shape"]==field["shape"]
                    refs=[]
                    for k,v in enumerate(field["chunks"]):
                        raw,_=block(original,v);logical+=len(raw)
                        previous=prior["chunks"][k] if compatible and k<len(prior["chunks"]) and prior["chunks"][k]["bytes"]==v["bytes"] else None
                        parent_key=previous["sha256"] if previous is not None else None
                        parent_raw=None
                        if previous is not None and archive.db.execute("select 1 from objects where digest=?",(parent_key,)).fetchone():
                            parent_raw=block(original,previous)[0]
                        key,n=archive.put(raw,width,CANDIDATES,parent_key,parent_raw)
                        assert key==v["sha256"]
                        refs.append({"sha256":key,"bytes":len(raw)});stored+=n
                    new_fields[name]={"dtype":field["dtype"],"shape":field["shape"],"chunks":refs}
                assert new_fields==current
                parent_cp=r["checkpoints"][i-1]["checkpoint"] if i else read(source/"contract_v1.json")["parent_checkpoint"]
                identity=(r["history_id"],r["branch_id"],mode,str(row["clock_s"]),row["clock_s"])
                key=archive.publish(identity,new_fields,row["checkpoint"],parent_cp)
                parents[mode]=current
                rows.append({"checkpoint":row["checkpoint"],"mode":mode,"clock_s":row["clock_s"],"source_manifest":ref,"manifest":key,"new_bytes":stored,"logical_bytes":logical,"elapsed_s":time.monotonic()-tick})
        write(out/"migration_progress.json",{"anchors":len(rows),"rows":rows,"elapsed_s":time.monotonic()-start})
        print("ANCHOR",i+1,len(r["checkpoints"]),"bytes",sum(x["new_bytes"] for x in rows),flush=True)
    # Store every accepted/rejected decision and observed event; lineage
    # references remain tied to the original R42 identifiers.
    seq=0
    with archive.db:
        for kind,events in (("ACCEPTED",r["accepted"]),("REJECTED",r["rejected"])):
            for event in events:
                archive.db.execute("insert into events values (?,?,?,?,?,?)",(r["history_id"],r["branch_id"],seq,event["clock_s"],kind,json.dumps(event,sort_keys=True)))
                seq+=1
    inventory=archive.recovery_inventory();assert not any(inventory.values())
    write(out/"migration_result.json",{"verdict":"PASS_MIGRATION","anchors":len(rows),"rows":rows,"packed_bytes":sum(x["new_bytes"] for x in rows),"logical_bytes":sum(x["logical_bytes"] for x in rows),"maximum_delta_depth":archive.db.execute("select max(depth) from objects").fetchone()[0],"object_count":archive.db.execute("select count(*) from objects").fetchone()[0],"event_count":seq,"elapsed_s":time.monotonic()-start,"recovery_inventory":inventory})
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
