"""Reproduce an independently chosen physical checkpoint interval."""
from pathlib import Path
import json
import sys
import time
from campaign import read,restore,equal,step_twice
from secular import Secular
from secular_updated import ThermalMidpoint

def replay(work,index,output):
    root=work/"physical_campaign"
    source=read(root/"progress.json")
    rows=source["accepted"];records=source["checkpoints"]
    row=rows[index-1]
    prior=records[index-1]["payloads"]["nominal"]
    after=records[index]["payloads"]["nominal"]
    a=restore(root/"payloads"/prior["file"],prior["sha256"])
    b=restore(root/"payloads"/after["file"],after["sha256"])
    model=(ThermalMidpoint if row.get("thermal_operator")=="midpoint_reevaluation" else Secular)(work/"phase_reference",work/"prestress_volume16")
    start=time.monotonic()
    got,reports=step_twice(model,a,row["dt_s"],1.)
    exact=equal(got,b)
    # Independent rerun from actual checkpoint must reproduce every raw
    # state field. Timing observations are inherently run-specific.
    result={"checkpoint":records[index]["checkpoint"],"previous_checkpoint":records[index-1]["checkpoint"],
        "clock_s":row["clock_s"],"dt_s":row["dt_s"],"restart_vs_uninterrupted_exact":bool(exact),"wall_s":time.monotonic()-start}
    output.write_text(json.dumps(result,indent=2)+"\n")
    assert exact,result
if __name__=="__main__":
    replay(Path(sys.argv[1]),int(sys.argv[2]),Path(sys.argv[3]))
