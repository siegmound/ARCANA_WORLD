"""Audit the ratified grouped SOURCE schedule and historical brackets."""
from pathlib import Path
import sys
from run_r41 import read,write,MODES
from provider_r44 import HistoricalProvider,HistoricalRequest
from arcana_g47_archive import sha
def main(root,work,out):
    r=read(root/"result.json");p=read(work/"paused_result.json")
    c=read(work/"launch_contract_v7.json");pre=read(work/"pair_preflight.json");a=read(work/"guard_audit.json")
    assert r["status"]!="RUNNING"
    assert r["events"][:len(p["events"])]==p["events"]
    reviewed={tuple(x["pair"]) for x in pre["pairs"].values()}
    edges={}
    for row in a["edge_rows"]:edges.setdefault(tuple(row["pair"]),set()).add(row["boundary_id"])
    queue=[x for x in c["P09"]["known_future_reference_crossings"] if x["clock_s"]>p["clock_s"]+c["clock_representational_tolerance_s"]]
    eps=c["clock_representational_tolerance_s"];previous=p["final_checkpoint"];clock=p["clock_s"];elapsed=0
    interior=[];new_pairs=0;count=0;event_records=r["events"][len(p["events"]):]
    for row,report in zip(r["checkpoints"][p["new_physical_times"]:],r["accepted"][p["new_physical_times"]:]):
        end=row["clock_s"];assert row["parent"]==previous and abs(end-clock-report["dt_s"])<=eps and end<=report["forcing_segment_end_s"]+eps
        expected=[x for x in queue if x["clock_s"]<=end+eps]
        actual=report["events"]
        assert [(x["boundary_id"],x["threshold_m"]) for x in expected]==[(x["boundary_id"],x["threshold_m"]) for x in actual]
        groups={tuple(x["pair"]) for x in expected};new=groups-reviewed
        assert set(report["pair_review_receipts"])=={":".join(map(str,x)) for x in new}
        for e in actual:
            pair=tuple(e["pair"]);assert e["physical_event"] is False
            assert e["bracket_clock_s"]==[clock,end] and e["preceding_checkpoint"]==previous
            assert clock-eps<=e["clock_s"]<=end+eps
            assert not e["materialized_state_at_crossing"] or abs(e["clock_s"]-end)<=eps
            if pair in new:
                assert abs(e["clock_s"]-end)<=eps
                assert e["disposition"]=="CONDITIONAL_PAIR_FIRST_ELIGIBILITY_REVIEW_PASS"
            else:
                assert e["disposition"]=="PRE_ADJUDICATED_PAIR_ANALYTIC_ELIGIBILITY" and e["pair_review_clock_s"]<=clock+eps
            logged=event_records[count];assert logged==dict(e,checkpoint=row["checkpoint"])
            count+=1
            if not e["materialized_state_at_crossing"]:interior.append(logged)
        support=set().union(*(edges[x] for x in groups)) if groups else set()
        for mode in MODES:
            q=report["independent_postflight"][mode]
            assert q["minimum_oriented_determinant"]>0 and q["phase_margin_K"]>0 and q["max_yield_ratio"]<=1+1e-12
            assert set(q["event_support"])==support
            assert all(max(x["yield"])<=1+1e-12 and min(x["step_area_ratio"])>0 for x in q["event_support"].values())
        new_pairs+=len(new);reviewed|=new
        queue=[x for x in queue if x not in expected]
        clock=end;previous=row["checkpoint"]
    assert count==len(event_records) and previous==r["final_checkpoint"]
    assert reviewed=={tuple(x["pair"]) for x in r["reviewed_pairs"].values()}
    provider=HistoricalProvider(root/"archive")
    try:
        for e in interior[:10]:
            result=provider.query(HistoricalRequest(r["history_id"],r["branch_id"],"nominal",e["clock_s"],"u",(0,)))
            assert result["authority"]=="UNKNOWN" and result["preceding_anchor"]["checkpoint"]==e["preceding_checkpoint"]
    finally:provider.close()
    write(out,{"verdict":"PASS_GROUPED_ELIGIBILITY_LINEAGE","pause_checkpoint":p["final_checkpoint"],"final_checkpoint":r["final_checkpoint"],"new_grouped_checkpoints":len(r["checkpoints"])-len(p["checkpoints"]),"new_grouped_crossings":count,"interior_analytic_crossings":len(interior),"new_pair_first_crossings":new_pairs,"reviewed_pairs":len(reviewed),"remaining_edge_crossings":len(queue),"interior_query_unknown_checked":min(len(interior),10),"physical_event":False,"pair_preflight_sha256":sha(work/"pair_preflight.json")})
    print("GROUPED_ELIGIBILITY_VERIFIED",count,new_pairs,len(interior),flush=True)
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
