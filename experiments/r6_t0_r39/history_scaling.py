"""Measure isolated HistoryStore and content-addressed restart growth."""
from pathlib import Path
import hashlib
import json
import statistics
import sys
import time
import zlib
import numpy as np
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.identity import HistoryId, BranchId
from arcana_worldsim.r6.state import AuthorityClass, SupportClass, TimeSupport, SpatialSupport, DomainStateEnvelope
from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.checkpoint import CheckpointEnvelope
from arcana_worldsim.r6.query import HistoryQueryService
from scaling import mem,write
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"r6_r3"))
from history_r2 import Archive,digest

def size(path):
    return sum(f.stat().st_size for f in path.rglob("*") if f.is_file())

def measure(work):
    root=work/"fixture_history"
    store=HistoryStore(root)
    hist=str(HistoryId.from_payload({"R39":"manufactured storage benchmark"}))
    branch=str(BranchId.from_payload({"history":hist,"scope":"fixture"}))
    parent=None;prevcp=None;prevprov=None;results=[];latencies=[]
    for i in range(128):
        t=time.perf_counter()
        values=(np.sin(np.arange(256)*.01)+i*.0001).tolist()
        provenance=ProvenanceRecord.create(activity="R39 manufactured history fixture",input_refs=() if parent is None else (parent,),
            source_refs=(),parent_provenance_ids=() if prevprov is None else (prevprov,),attributes={"fixture":True})
        state=DomainStateEnvelope.create(history_id=hist,branch_id=branch,domain="R39_manufactured",
            time_support=TimeSupport(str(i),"benchmark_seconds","SNAPSHOT"),spatial_support=SpatialSupport("fixture",("cell",),"256 scalar payload"),
            support_class=SupportClass.FIXTURE_ONLY,authority_class=AuthorityClass.FIXTURE_ONLY,value={"values":values},
            provenance_ids=(str(provenance.record_id),),parent_state_ids=() if parent is None else (parent,),applicability={"canonical":False})
        checkpoint=CheckpointEnvelope.create(history_id=hist,branch_id=branch,time_key=str(i),restart_state_ids=(str(state.state_id),),
            retained_history_state_ids=(str(state.state_id),),runtime_identity={"fixture":"R39"},configuration={"payload":256},
            seed_lineage={},parent_checkpoint_id=prevcp)
        store.append_transaction((provenance,state,checkpoint))
        latencies.append(time.perf_counter()-t)
        parent=str(state.state_id);prevcp=str(checkpoint.checkpoint_id);prevprov=str(provenance.record_id)
        if i+1 in (8,16,32,64,128):
            t=time.perf_counter()
            reopened=HistoryStore(root);checkpoint_dict=reopened.read_checkpoint(prevcp)
            restart=reopened.read_state(checkpoint_dict["restart_state_ids"][0])
            restart_s=time.perf_counter()-t
            assert list(restart.value["values"])==values
            t=time.perf_counter();query=HistoryQueryService(reopened).state_at(history_id=hist,branch_id=branch,domain="R39_manufactured",time_key=str(i))
            query_s=time.perf_counter()-t
            assert str(query.state.state_id)==parent
            results.append({"checkpoints":i+1,"stored_bytes":size(root),"median_append_s":statistics.median(latencies),
                "restart_s":restart_s,"query_s":query_s,"lineage":"PASS","checkpoint":prevcp})
            write(work/f"history_fixture_{i+1}.json",results[-1])
    # Existing durable content-addressed archive applied to actual manufactured
    # full SOURCE checkpoint bytes. Two change patterns bracket dedup utility.
    raw=zlib.decompress((work/"global_SOURCE_checkpoint_0.z").read_bytes())
    original=np.frombuffer(raw,dtype="<f8").copy()
    reports=[]
    for pattern in ("localized","global"):
        archive=Archive(work/f"chunks_{pattern}")
        source=work/f"chunk_source_{pattern}";source.mkdir()
        (source/"payload.bin").write_bytes(raw)
        full_bytes=0;rows=[]
        for i in range(32):
            values=original.copy()
            if pattern=="localized":values[:256]+=i*.00001
            else:values+=i*.00001
            content=values.tobytes()
            (source/"payload.bin").write_bytes(content)
            full_bytes+=len(zlib.compress(content,6))
            t=time.perf_counter()
            manifest=archive.build(source,{"payload.bin":digest(content)},"zlib6",{"parents":[] if i==0 else [str(i-1)],"domain":"R39_fixture","time":i,"bbox":[0,1,0,1]})
            archive.publish(str(i),manifest)
            append_s=time.perf_counter()-t
            if i+1 in (1,8,16,32):
                dest=work/f"restore_{pattern}_{i+1}";dest.mkdir()
                t=time.perf_counter();archive.restore(str(i),dest);restart_s=time.perf_counter()-t
                assert (dest/"payload.bin").read_bytes()==content
                t=time.perf_counter();query=archive.query("R39_fixture",i,[0,1,0,1]);query_s=time.perf_counter()-t
                assert query["matches"]==[str(i)]
                rows.append({"checkpoints":i+1,"full_compressed_bytes":full_bytes,"content_addressed_bytes":size(archive.path),
                    "unique_chunks":len(list((archive.path/"chunks").iterdir())),"append_s":append_s,"restart_s":restart_s,"query_s":query_s,
                    "exact_restore":True})
        archive.db.close();reports.append({"pattern":pattern,"rows":rows})
    write(work/"history_scaling.json",{"HistoryStore":results,"content_addressed":reports,"memory":mem(),
        "scope":"manufactured fixture only","temporal_anchors":"full reconstructible chunk manifests at every checkpoint, event/coarsening policies evaluated by projection"})
if __name__=="__main__":
    measure(Path(sys.argv[1]))
