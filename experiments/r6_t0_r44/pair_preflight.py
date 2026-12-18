"""Pre-adjudicate the full support of already-reviewed SOURCE pairs."""
from pathlib import Path
import sys,json
import numpy as np
from run_r41 import read,write,MODES,YEAR,ACCEPT
from arcana_g47_archive import sha
from causal_archive import durable_install,json_bytes

def main(root,work,out):
    r=read(root/"result.json");g=read(work/"event_geometry.json")
    c=read(work/"launch_contract_v6.json")
    v=read(work/"final_verification.json")
    assert r["status"]!="RUNNING" and r["final_checkpoint"]==g["checkpoint"]==v["checkpoint"]
    assert v["verdict"]=="PASS_R44_ADMITTED_HISTORY_REPLAY"
    assert len(g["edges"])==1983 and g["owners"]==12
    reviewed={tuple(x["pair"]) for x in r["events"]}
    pairs={}
    for pair in sorted(reviewed):
        rows=[x for x in g["edges"] if tuple(x["pair"])==pair]
        assert rows
        modes={}
        for mode in MODES:
            q=v["independent_postflight"][mode]
            assert q["phase_margin_K"]>0 and q["equilibrium_relative"]<=ACCEPT["equilibrium"] and q["angular_reference_drift"]<.001 and q["minimum_oriented_determinant"]>0
            assert g["per_owner_material_stock_audit"][mode]["conforming_shared_trace"]
            ratios=np.asarray([x[mode]["adjacent_yield_ratio"] for x in rows]);areas=np.asarray([x[mode]["adjacent_area_ratio_from_R42"] for x in rows])
            assert ratios.max()<=1+1e-12 and areas.min()>0
            modes[mode]={"max_yield_ratio":float(ratios.max()),"area_ratio_range":list(map(float,(areas.min(),areas.max()))),"phase_margin_K":q["phase_margin_K"],"owner_mass_partition_relative":g["per_owner_material_stock_audit"][mode]["partition_relative_residual"]}
        pairs[":".join(map(str,pair))]={"pair":list(pair),"edge_count":len(rows),"full_support_verified":True,"review_checkpoint":r["final_checkpoint"],"review_clock_s":r["clock_s"],"modes":modes,"authority":"R44 ratified conditional existing continuum; actual rift state UNKNOWN"}
    queue=[x for x in c["P09"]["known_future_reference_crossings"] if x["clock_s"]>r["clock_s"]+c["clock_representational_tolerance_s"]]
    next_clock=min((x["clock_s"] for x in queue if tuple(x["pair"]) not in reviewed),default=c["target_s"])
    end=min(next_clock,r["clock_s"]+1000*YEAR,c["target_s"])
    crossings=[x for x in queue if x["clock_s"]<=end+c["clock_representational_tolerance_s"]]
    assert all(tuple(x["pair"]) in reviewed or abs(x["clock_s"]-end)<=c["clock_representational_tolerance_s"] for x in crossings)
    result={"schema":"ARCANA_R44_GROUPED_EXISTING_SOURCE_PAIR_PREFLIGHT_V1","verdict":"PASS_PRE_ADJUDICATED_EXISTING_PAIRS","authority":"User explicitly ratified first crossing per existing SOURCE pair as mandatory guard; subsequent edge eligibility crossings analytic with checkpoint brackets and unchanged conditional continuum","checkpoint":r["final_checkpoint"],"clock_s":r["clock_s"],"pairs":pairs,"next_forcing_review_s":end,"next_unreviewed_pair_first_crossing_s":next_clock,"planned_reference_crossings":crossings,"remaining_edge_crossings":len(queue),"remaining_first_pair_crossings":len({tuple(x["pair"]) for x in queue}-reviewed),"event_geometry_sha256":sha(work/"event_geometry.json"),"paused_history_verification_sha256":sha(work/"final_verification.json"),"threshold_interval_m":[5000.,30000.],"threshold_sampled":False,"physical_rift_state":None,"topology_change":False,"new_physical_times":0}
    durable_install(out,json_bytes(result)+b"\n")
    print("PAIR_PREFLIGHT_PASS",list(pairs),end/YEAR,"crossings in window",len(crossings),flush=True)

if __name__=="__main__":main(*map(Path,sys.argv[1:]))
