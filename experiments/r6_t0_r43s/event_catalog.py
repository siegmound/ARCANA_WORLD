"""Populate the exact causal ordering and historical event evidence."""
from pathlib import Path
import json,sys
from causal_archive import CausalArchive
from run_r41 import read,write
from codec import digest
def main(source,root,out):
    r=read(source/"result.json");events=[]
    contracts={k:digest((source/k).read_bytes()) for k in ("contract_v1.json","contract_v2.json","contract.json")}
    for i,row in enumerate(r["accepted"]):
        version="contract.json" if row.get("endpoint_projected") else "contract_v2.json" if row.get("thermal_corrected") else "contract_v1.json"
        events.append((row["clock_s"]-row["dt_s"],1,i,"ACCEPTED",row|{"operator_contract_sha256":contracts[version]}))
    for i,row in enumerate(r["rejected"]):
        events.append((row["clock_s"],0,i,"REJECTED",row))
    physical=read(source.parent/"event_history.json")
    for i,row in enumerate(physical["events"]):
        events.append((row["between_clock_s"][1],2,i,"OBSERVED_OWNERSHIP_INTERVAL",row))
    guard=read(source.parent/"event_assessment.json")
    events.append((guard["clock_s"],3,0,"SOURCE_GUARD",guard))
    events.sort(key=lambda x:x[:3])
    a=CausalArchive(root,max_depth=4)
    with a.db:
        a.db.execute("delete from events where history_id=? and branch_id=?",(r["history_id"],r["branch_id"]))
        for sequence,(clock,_,i,kind,payload) in enumerate(events):
            a.db.execute("insert into events values (?,?,?,?,?,?)",(r["history_id"],r["branch_id"],sequence,clock,kind,json.dumps(payload,sort_keys=True)))
    counts={row[0]:row[1] for row in a.db.execute("select kind,count(*) from events group by kind")}
    a.close()
    write(out,{"verdict":"PASS_CAUSAL_EVENT_ORDER","counts":counts,"operator_contract_sha256":contracts,"event_count":len(events),"SOURCE_guard":"eligibility evidence; no physical event applied"})
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
