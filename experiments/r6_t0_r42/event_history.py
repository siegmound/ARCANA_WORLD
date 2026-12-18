"""Reconstruct observed shoreline ownership transitions on exact physical anchors."""
from run_r42 import *
def main(root,r41,out):
    r=read(root/"result.json");inherited=read(r41/"result.json")
    chunks=ChunkStore(root/"chunks")
    first=inherited["checkpoints"][-1]
    states={k:recover(r41/"payloads"/v["file"],v) for k,v in first["payloads"].items()}
    wet={k:v["geo"]["sea"]>v["geo"]["z"] for k,v in states.items()}
    last_clock=first["clock_s"]
    events=[]
    for row in r["checkpoints"]:
        for k,ref in row["payloads"].items():
            state=chunks.load(ref["manifest"]);mask=state["geo"]["sea"]>state["geo"]["z"]
            changed=np.flatnonzero(mask!=wet[k])
            if len(changed):
                events.append({"mode":k,"between_clock_s":[last_clock,row["clock_s"]],"anchor":row["checkpoint"],"wet_to_dry_count":int(np.count_nonzero(wet[k]&~mask)),"dry_to_wet_count":int(np.count_nonzero(~wet[k]&mask)),"node_support_sha256":hashlib.sha256(np.asarray(changed,dtype=np.int64).tobytes()).hexdigest(),"exact_crossing_time":None,"authority":"observed endpoint ownership transition; temporal interval only"})
            wet[k]=mask
        last_clock=row["clock_s"]
    write(out,{"schema":"R42_EXPERIMENTAL_SHORELINE_OWNERSHIP_EVENTS_V1","history_id":r["history_id"],"events":events,"SOURCE_event_guard_clock_s":read(root/"contract.json")["event_earliest_year"]*YEAR,"SOURCE_event_status":r["status"],"topology_change_executed":False})
if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))
