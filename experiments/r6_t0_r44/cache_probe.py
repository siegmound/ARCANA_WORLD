"""Real-archive readback parity and elapsed time with bounded block cache."""
from pathlib import Path
import sys,time,hashlib
from run_r41 import read,write,MODES
from restart_writer import RestartWriter
from verification_cache import CachedRestartWriter
def main(root,out):
    r=read(root/"result.json")
    selected=r["checkpoints"][15:20]
    assert len(selected)==5
    results={}
    for name,cls in (("current",RestartWriter),("cache",CachedRestartWriter)):
        t=time.monotonic();reader=cls(root/"archive",readonly=True);checks={};raw=0
        for row in selected:
            cp=row["checkpoint"]
            for mode,key in row["manifests"].items():
                for field in reader.archive.manifest(key):
                    values=reader.query(cp,mode,field).tobytes()
                    checks[f"{cp}/{mode}/{field}"]=hashlib.sha256(values).hexdigest();raw+=len(values)
        results[name]={"elapsed_s":time.monotonic()-t,"raw_bytes":raw,"field_sha256":checks,"cache_hits":getattr(reader,"hits",0),"cache_misses":getattr(reader,"misses",0)}
        reader.close()
    assert results["current"]["field_sha256"]==results["cache"]["field_sha256"]
    write(out,{"verdict":"PASS_VERIFICATION_CACHE_REAL_RAW_BYTES","checkpoints":[x["checkpoint"] for x in selected],"results":{k:{j:v for j,v in x.items() if j!="field_sha256"} for k,x in results.items()},"field_hash_count":len(results["current"]["field_sha256"])})
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
