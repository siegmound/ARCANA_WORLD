"""Read-only measured codec coupon on original R42 blocks."""
import argparse,csv,json,time,sys,resource,os
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from codec import *
EXPECTED="r6checkpoint_e1a741fb020b79f9d85766ffaef19a1beb131487328b76a69caeb6fd2d9dfdd9"
MODES=("nominal","lower_viscosity","upper_viscosity")
def manifest(root,key):
    data=(root/"manifests"/(key+".json")).read_bytes()
    if digest(data)!=key:raise ValueError("manifest hash")
    return json.loads(data)["fields"]
def block(root,ref):
    key=ref["sha256"];packed=(root/"objects"/key[:2]/(key+".zst")).read_bytes()
    raw=decompress(packed,ref["bytes"])
    if digest(raw)!=key:raise ValueError("block hash")
    return raw,len(packed)
def probe(job):
    root,prev,cur,mode,name,k,field,ref,oldref=job
    raw,baseline=block(root,ref)
    parent=block(root,oldref)[0] if oldref is not None else None
    width=np.dtype(field["dtype"]).itemsize
    kinds=["raw","shuffle","bitshuffle"]
    if parent is not None:kinds+=["xor","xor_shuffle","xor_bitshuffle"]
    rows=[]
    for kind in kinds:
        for level in (1,3,6):
            start=time.perf_counter();packed=encode(raw,width,kind,level,parent);et=time.perf_counter()-start
            start=time.perf_counter();back=decode(packed,len(raw),width,kind,parent);dt=time.perf_counter()-start
            if back!=raw:raise ValueError("round trip")
            rows.append({"checkpoint":cur["checkpoint"],"parent_checkpoint":prev["checkpoint"],"clock_s":cur["clock_s"],"mode":mode,"field":name,"block":k,"dtype":field["dtype"],"shape":json.dumps(field["shape"]),"raw_bytes":len(raw),"baseline_packed_bytes":baseline,"same_digest_as_parent":oldref is not None and ref["sha256"]==oldref["sha256"],"parent_compatible":parent is not None,"codec":kind,"level":level,"packed_bytes":len(packed),"encode_s":et,"decode_s":dt})
    return rows
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--out",type=Path,required=True);ap.add_argument("--seconds",type=int,default=3600);ap.add_argument("--workers",type=int,default=8);ap.add_argument("--all-pairs",action="store_true")
    args=ap.parse_args();root=args.root.resolve();out=args.out.resolve()
    if out.is_relative_to(root) or out.exists() or not 0<args.seconds<=13800 or not 1<=args.workers<=16:raise ValueError("invalid bounded campaign")
    resource.setrlimit(resource.RLIMIT_AS,(16*2**30,16*2**30))
    r=json.loads((root/"result.json").read_bytes());assert r["final_checkpoint"]==EXPECTED and len(r["accepted"])==55
    rows=r["checkpoints"];pairs=range(1,len(rows)) if args.all_pairs else sorted({1,len(rows)//2,len(rows)-1})
    chunks=root/"chunks";jobs=[]
    for i in pairs:
        for mode in MODES:
            prev,cur=rows[i-1:i+1]
            a=manifest(chunks,prev["payloads"][mode]["manifest"]);b=manifest(chunks,cur["payloads"][mode]["manifest"])
            for name,field in b.items():
                old=a.get(name)
                compatible=old is not None and old["dtype"]==field["dtype"] and old["shape"]==field["shape"]
                for k,ref in enumerate(field["chunks"]):
                    oldref=old["chunks"][k] if compatible and k<len(old["chunks"]) and old["chunks"][k]["bytes"]==ref["bytes"] else None
                    jobs.append((chunks,prev,cur,mode,name,k,field,ref,oldref))
    start=time.monotonic();nrows=0
    with out.open("x",newline="") as stream,ProcessPoolExecutor(max_workers=args.workers) as pool:
        writer=None
        for offset in range(0,len(jobs),args.workers):
            if time.monotonic()-start>=args.seconds:print("PARTIAL_TIME_LIMIT",nrows,flush=True);return 2
            for batch in pool.map(probe,jobs[offset:offset+args.workers]):
                if writer is None:writer=csv.DictWriter(stream,fieldnames=batch[0].keys());writer.writeheader()
                writer.writerows(batch);nrows+=len(batch)
            stream.flush()
            if offset%(args.workers*10)==0:print("PROGRESS",offset,len(jobs),nrows,flush=True)
    print("COMPLETE_CODEC_COUPON",nrows,"rows",flush=True);return 0
if __name__=="__main__":sys.exit(main())
