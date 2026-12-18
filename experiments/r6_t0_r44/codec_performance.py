"""Measure exact lower-cost codec choices on actual R44 restart blocks."""
from pathlib import Path
import sys,time,json
import numpy as np
from run_r41 import read,write,MODES
from causal_archive import CausalArchive
from codec import encode,decode

def main(root,out):
    r=read(root/"result.json");assert r["status"]!="RUNNING"
    a=CausalArchive(root/"archive/causal",readonly=True);rows=[]
    cur=r["checkpoints"][-1];prev=r["checkpoints"][-2]
    for mode in MODES:
        f=a.manifest(cur["manifests"][mode]);p=a.manifest(prev["manifests"][mode])
        for name in ("stress","heat","u","geo/radial","geo/face"):
            meta=f[name];old=p[name];width=np.dtype(meta["dtype"]).itemsize
            count=len(meta["chunks"]);indices=sorted(set(np.linspace(0,count-1,min(count,12 if name=="stress" else 2),dtype=int).tolist()))
            for i in indices:
                raw=a.read_block(meta["chunks"][i]["sha256"])
                parent=a.read_block(old["chunks"][i]["sha256"]) if old["shape"]==meta["shape"] and old["dtype"]==meta["dtype"] and old["chunks"][i]["bytes"]==len(raw) else None
                options=[]
                for codec,level in (("raw",1),("shuffle",6),("xor_shuffle",6),("shuffle",3),("xor_shuffle",3),("shuffle",1),("xor_shuffle",1)):
                    if codec.startswith("xor") and parent is None:continue
                    start=time.monotonic();packed=encode(raw,width,codec,level,parent);enc=time.monotonic()-start
                    start=time.monotonic();assert decode(packed,len(raw),width,codec,parent)==raw;dec=time.monotonic()-start
                    options.append({"codec":codec,"level":level,"bytes":len(packed),"encode_s":enc,"decode_s":dec})
                def policy(selection):
                    candidates=[x for x in options if (x["codec"],x["level"]) in selection]
                    best=min(candidates,key=lambda x:x["bytes"])
                    return {"bytes":best["bytes"],"encode_s":sum(x["encode_s"] for x in candidates),"codec":best["codec"],"level":best["level"]}
                rows.append({"mode":mode,"field":name,"block":i,"raw_bytes":len(raw),"options":options,"current":policy({("raw",1),("shuffle",6),("xor_shuffle",6)}),"fast3":policy({("shuffle",3),("xor_shuffle",3)}),"fast1":policy({("shuffle",1),("xor_shuffle",1)})})
    a.close()
    def summary(data):
        return {key:{"bytes":sum(x[key]["bytes"] for x in data),"encode_s":sum(x[key]["encode_s"] for x in data)} for key in ("current","fast3","fast1")}
    write(out,{"checkpoint":cur["checkpoint"],"scope":"real lossless byte codec coupon, no physical advancement","rows":rows,"all":summary(rows),"stress":summary([x for x in rows if x["field"]=="stress"])})
    print("CODEC_PERFORMANCE_PASS",len(rows),flush=True)
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
