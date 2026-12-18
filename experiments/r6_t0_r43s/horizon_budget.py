"""Measure the 210 Ma quiet-period anchor spacing implied by actual custody."""
from pathlib import Path
import math,sys,os
from run_r41 import read,write
def bytes_on_disk(root):
    seen=set();total=0
    for p in root.rglob("*"):
        try:s=p.stat()
        except FileNotFoundError:continue
        if p.is_file() and (s.st_dev,s.st_ino) not in seen:
            seen.add((s.st_dev,s.st_ino));total+=s.st_blocks*512
    return total
def main(work):
    p=read(work/"storage_plan.json");s=read(work/"sparse_morton_result.json") if (work/"sparse_morton_result.json").exists() else read(work/"sparse_archive_result.json")
    # Actual materialized independent anchors, including shared static data.
    anchor=s["packed_bytes"]/s["selected_time_anchors"]
    current=bytes_on_disk(work)
    # Model three custody instances: working data, sealed archive and fresh restore.
    # Hardlink staging is excluded. No release of protected existing copies assumed.
    estimated_custody=p["existing_custody_bytes"]+3*current
    rate=p["measured_R42_wall_seconds_per_year"]
    rows=[]
    for years in (21_000_000,210_000_000):
        span=years-27123.405156307464
        steps=math.ceil(span*p["measured_accepted_steps_per_year"])
        log_bytes=steps*p["measured_mean_step_summary_bytes"]
        for budget in (300e9,400e9,500e9):
            available=max(0,budget-estimated_custody-log_bytes)
            max_anchors=math.floor(available/anchor)
            for event_density in (0,.25,1,10):
                event_anchors=math.ceil(span/1e6*event_density)
                intervals=max_anchors-event_anchors-1
                spacing=span/intervals if intervals>0 else None
                rows.append({"horizon_years":years,"archive_envelope_bytes":int(budget),"reserved_outside_archive_bytes":int(500e9-budget),"event_anchors_per_Ma_scenario":event_density,"event_anchor_count":event_anchors,"max_total_exact_anchors":max_anchors,"minimum_mean_quiet_interval_years":spacing,"conditional_replay_wall_s":None if spacing is None else spacing*rate,"single_execution_replay_possible":spacing is not None and spacing*rate<=14400,"step_summary_bytes":int(log_bytes),"available_anchor_bytes":int(available)})
    write(work/"long_horizon_budget.json",{"measured_sparse_MSRS_anchor_bytes":anchor,"measured_existing_custody_bytes":p["existing_custody_bytes"],"measured_R43_work_bytes_before_pack":current,"estimated_custody_after_archive_and_restore_bytes":estimated_custody,"conditional_R42_rate_s_per_year":rate,"maximum_physical_year_span_for_4h_replay_at_measured_rate":14400/rate,"projections":rows,"scope":"conditional resource design; physical model beyond SOURCE guard and future layer/event densities are unknown. Exact continuation anchor always retained; coarse accepted-state summaries carry basic fields and provenance; a coarse historical query does not create an exact physical state."})
if __name__=="__main__":main(Path(sys.argv[1]))
