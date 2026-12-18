"""Measure and qualify an alternative exact writer on two real checkpoints."""
from pathlib import Path
import sys,time,json
import numpy as np
from run_r41 import read,write,MODES,HistoryStore
from run_r44 import unpack
from restart_writer import RestartWriter,CODECS
from chunks import flatten

def main(root,out,report):
    if out.exists():raise FileExistsError(out)
    r=read(root/"result.json");assert r["status"]!="RUNNING"
    selected=r["checkpoints"][-2:]
    original=RestartWriter(root/"archive",readonly=True)
    inputs=[]
    for row in selected:
        cp=row["checkpoint"]
        envelope=json.loads(original.query(cp,"nominal","restart_envelope").tobytes())
        states={mode:unpack(original,cp,mode) for mode in MODES}
        inputs.append((row,envelope,states))
    original.close()
    store=HistoryStore(root/"history")
    results={}
    for policy,codecs in (("current",CODECS),("fast1",(("shuffle",1),("xor_shuffle",1)))):
        writer=RestartWriter(out/policy,codecs=codecs)
        refs=None;rows=[]
        for row,envelope,states in inputs:
            identity=(r["history_id"],r["branch_id"],row["clock_s"])
            start=time.monotonic()
            prepared=writer.prepare(identity,row["parent"],states,envelope,refs)
            prepare_s=time.monotonic()-start
            start=time.monotonic()
            refs=writer.publish(identity,row["checkpoint"],row["parent"],prepared)
            writer.reconcile(identity,row["checkpoint"],row["parent"],refs,store,{"kind":"EXACT_PARENT_RESTORATION","source_manifests":row["manifests"],"coupon":True})
            reconcile_s=time.monotonic()-start
            for mode in MODES:
                for field,value in flatten(states[mode]):
                    expected=np.asarray(value)
                    actual=writer.query(row["checkpoint"],mode,field)
                    assert actual.dtype==expected.dtype and actual.shape==expected.shape and actual.tobytes()==expected.tobytes(),(policy,mode,field)
            rows.append({"checkpoint":row["checkpoint"],"prepare_s":prepare_s,"publish_reconcile_s":reconcile_s,"manifests":refs,"bytes_exact":True})
        packed=writer.archive.db.execute("select sum(packed_size) from objects").fetchone()[0]
        writer.close()
        results[policy]={"rows":rows,"packed_bytes":packed,"prepare_s":sum(x["prepare_s"] for x in rows),"publish_reconcile_s":sum(x["publish_reconcile_s"] for x in rows)}
    write(report,{"verdict":"PASS_FAST_WRITER_REAL_ANCHORS","new_physical_times":0,"policies":results,"physical_state_unchanged":True})
    print("FAST_WRITER_COUPON_PASS",flush=True)
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
