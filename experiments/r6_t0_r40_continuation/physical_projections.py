"""Measured physical campaign cost projections, conditional on operator and scope."""
from pathlib import Path
import math
import json
import statistics
import sys
from global_initialization import read,SECONDS_PER_YEAR
YEAR=SECONDS_PER_YEAR

def main(work,output,milestone):
    root=work/"physical_campaign"
    p=read(root/"progress.json")
    rows=[r for r in p["accepted"] if r["clock_s"]<=milestone*YEAR+1e-5]
    assert rows[-1]["clock_s"]>=milestone*YEAR-1e-5
    rejected=[r for r in p["rejected"] if r["clock_s"]<milestone*YEAR]
    accepted_wall=sum(r["trial_wall_s"]+r["checkpoint_wall_s"] for r in rows)
    rejected_wall=sum(r["wall_s"] for r in rejected)
    sizes=[sum(v["bytes"] for v in r["payloads"].values()) for r in rows]
    costs=[(r["trial_wall_s"]+r["checkpoint_wall_s"])/(r["dt_s"]/YEAR) for r in rows]
    count_per_year=len(rows)/milestone
    rejected_per_accepted=len(rejected)/len(rows)
    nominal=(accepted_wall+rejected_wall)/milestone
    # Resource samples include the actual aggregate CPU usage of all
    # physics workers and independent replay processes; conservative
    # requested CPU-hours bounds use the allocated eight logical CPUs.
    projected=[]
    for years in (100,1000,10000):
        for label,seconds,step_per_year,rej,check_per_year in (
            ("optimistic",min(costs),1/max(r["dt_s"]/YEAR for r in rows),0.,1.),
            ("nominal",nominal,count_per_year,rejected_per_accepted,count_per_year),
            ("conservative",max(costs)*(1+max(rejected_per_accepted,1.)),max(count_per_year,4.),max(rejected_per_accepted,1.),max(count_per_year,4.))):
            steps=math.ceil(years*step_per_year)
            attempts=math.ceil(steps*(1+rej))
            checkpoints=math.ceil(years*check_per_year)+1
            runtime=years*seconds
            # One full plus two half nominal and four half sensitivity slabs.
            projected.append({"years":years,"scenario":label,"wall_seconds":runtime,"wall_days":runtime/86400,
                "CPU_hours_upper_8_logical_CPUs":runtime*8/3600,"GPU_hours":0,"accepted_slabs":steps,
                "attempted_slabs":attempts,"constitutive_equilibrium_step_invocations_upper":7*attempts,
                "checkpoint_count":checkpoints,"persistent_bytes_uncompressed":checkpoints*int(statistics.median(sizes)),
                "peak_measured_RSS_bytes":max(r["peak_RSS_bytes"] for r in rows)})
    output.write_text(json.dumps({"physical_milestone_years":milestone,"actual_clock_s":rows[-1]["clock_s"],
        "accepted":len(rows),"rejected":len(rejected),"measured_trial_and_checkpoint_wall_s":accepted_wall,
        "measured_rejected_wall_s":rejected_wall,"nominal_wall_s_per_physical_year":nominal,
        "checkpoint_payload_median_bytes":int(statistics.median(sizes)),"projected":projected,
        "scope":"conditional computational estimates for the measured reduced global membrane and preserved three-branch histories; no scientific authorization beyond the qualified milestone, SOURCE events and uncalibrated regime changes constrain further evolution"},indent=2)+"\n")
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3]))
