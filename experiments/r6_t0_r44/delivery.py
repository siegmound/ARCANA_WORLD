"""Generate audited viewer manifest, plots and measured storage projections."""
from pathlib import Path
import argparse
import json
import time
import numpy as np
from run_r41 import read,write,MODES,YEAR
from restart_writer import RestartWriter
from run_r44 import unpack
from guard_audit import paths,CHECKPOINT
from arcana_g47_archive import sha
from causal_archive import digest,json_bytes

def main(root,work,contract,verified,science_commit):
    r=read(root/"result.json");c=read(contract);verification=read(verified)
    assert r["status"]!="RUNNING" and verification["checkpoint"]==r["final_checkpoint"]
    assert verification["verdict"]=="PASS_R44_ADMITTED_HISTORY_REPLAY"
    r40,_=paths("R40_CONTINUATION","R6_T0_P1R40_CONTINUATION_20261218_NEW01","r40-continuation-fair.tar.zst")
    r41,_=paths("R41","R6_T0_P1R41_20261218_NEW01","r41-fair.tar.zst")
    r42,_=paths("R42","R6_T0_P1R42_20261218_NEW01","r42-fair.tar.zst")
    catalog=[]
    for stage,path in (("R40",r40/"physical_campaign"),("R41",r41/"campaign"),("R42",r42/"campaign")):
        for row in read(path/"result.json")["checkpoints"]:
            catalog.append({"stage":stage,"checkpoint":row["checkpoint"],"parent_checkpoint":catalog[-1]["checkpoint"] if catalog else None,"clock_s":row["clock_s"],"time_key":str(row["clock_s"]),"modes":list(MODES),"mesh_sha256":c["mesh_sha256"],"original_payloads":row["payloads"],"authority":"EXACT_ACCEPTED_STATE","support":"SOURCE_global","resolution_level":0})
    writer=RestartWriter(root/"archive",readonly=True)
    for row in r["checkpoints"]:
        commit=writer.committed(row["checkpoint"])
        catalog.append({"stage":"R44","checkpoint":row["checkpoint"],"parent_checkpoint":row["parent"],"clock_s":row["clock_s"],"time_key":str(row["clock_s"]),"modes":list(MODES),"mesh_sha256":c["mesh_sha256"],"causal_manifests":row["manifests"],"common_commit_sha256":sha(writer.marker(row["checkpoint"])),"authority":"EXACT_ACCEPTED_STATE","support":"SOURCE_global","resolution_level":0,"event_side":"shared_continuum_after_eligibility_review"})
    assert len({x["checkpoint"] for x in catalog})==len(catalog)==105+r["new_physical_times"]
    final={mode:unpack(writer,r["final_checkpoint"],mode) for mode in MODES}
    parent={mode:unpack(writer,CHECKPOINT,mode) for mode in MODES}
    final_meta=writer.archive.manifest(r["checkpoints"][-1]["manifests"]["nominal"])
    units={"u":"m","v":"m/s","stress":"Pa","basal":"N","heat":"J","prestrain":"1","ledger":"J","clock":"s","geo/z":"m","geo/a":"m","geo/b":"m","geo/sea":"m","geo/pressure":"Pa","geo/basal_pressure":"Pa","geo/mass":"kg","geo/radial":"1","geo/face":"sr","geo/omega":"sr","geo/force":"N","geo/energy":"J","geo/column_potential":"J/sr"}
    registry={n:{"dtype":v["dtype"],"shape":v["shape"],"unit":units.get(n),"authority":"EXACT_ACCEPTED_STATE","support":"SOURCE_global","resolution_level":0} for n,v in final_meta.items() if n in units}
    obj=writer.archive.db.execute("select count(*),sum(raw_size),sum(packed_size),max(depth) from objects").fetchone()
    allocated=sum(p.stat().st_blocks*512 for p in (root/"archive").rglob("*") if p.is_file())
    state_bytes=sum(np.asarray(v).nbytes for s in final.values() for k,v in s.items() if k!="geo")
    sample_times=[x["wall_s"] for x in r["accepted"]]
    advance=(r["clock_s"]-c["clock_s"])/YEAR
    rate=r["elapsed_wall_s"]/advance
    estimates={"qualified_duration_years":advance,"physical_step_count":r["new_physical_times"],"accepted_trial_seconds":sample_times,"campaign_cumulative_seconds":r["elapsed_wall_s"],"measured_seconds_per_year_in_current_event_dense_segment":rate,"conditional_linear_wall_s_remaining_to_100ka":rate*(100000-r["clock_s"]/YEAR),"object_count":obj[0],"logical_unique_bytes":obj[1],"packed_unique_bytes":obj[2],"max_delta_depth":obj[3],"allocated_archive_bytes":allocated,"mean_packed_bytes_per_temporal_anchor":obj[2]/(r["new_physical_times"]+1),"current_three_mode_non_geometry_raw_bytes":state_bytes,"21Ma_and_210Ma":"unqualified physical horizons; event density, adaptive solver cost and new-regime MSRS compression unknown; R43-S policy remains conditional"}
    write(work/"scaling.json",estimates)
    write(work/"catalog.json",catalog)
    manifest={"schema":"ARCANA_VIEWER_DELIVERY_R44_V1","campaign":"R6_T0_P1R44_20261218_NEW01","science_commit":science_commit,"baseline_scientific_commit":"4fc19890141554e9bda657b6a2c4bfc713026eec","baseline_closure_commit":"0be718d61929cd007a81a143cef5e7ca4814c3d3","baseline_evidence_commit":"ea28572d12bf0abcb9961f7d46c28a39eb134df0","history_id":r["history_id"],"branch_id":r["branch_id"],"modes":list(MODES),"final_checkpoint":r["final_checkpoint"],"clock_s":r["clock_s"],"target_s":c["target_s"],"stop_reason":r["status"],"next_guard_s":r["next_guard_s"],"catalog_sha256":sha(work/"catalog.json"),"catalog_count":len(catalog),"new_count":r["new_physical_times"],"mesh":{"sha256":c["mesh_sha256"],"vertices":64442,"triangles":128880,"owners":12,"coordinate_basis":"SOURCE material reference tangent east/north, evolving spherical radial unit vectors","resource":"inherited SOURCE loader pinned by R42/R43-V"},"fields":registry,"events":r["events"],"archive":{"local_relative_path":"work/guard-transfer/archive","common_commit_required":True,"provider":"experiments/r6_t0_r44/provider_r44.py","runtime_contract_sha256":sha(contract),"latest_manifest_by_mode":r["checkpoints"][-1]["manifests"]},"query_semantics":"exact common-committed anchors only; unavailable instants UNKNOWN plus preceding anchor; R40/R41 existing R43-V native routes; R42 R43-S provider","authority":"CONDITIONAL_EXPERIMENTAL_CONTINUUM","unknown":["physical rift geometry","weakness","Deep","climate","ocean dynamics"],"canonical":False,"WORLD_HISTORY_advances":0,"M01":0}
    write(work/"viewer_delivery_manifest.json",manifest)
    # Render actual evolving geometry and branch uncertainty, using only
    # values at materialized checkpoints.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,3,figsize=(17,7),layout="constrained")
    for col,mode in enumerate(MODES):
        s=final[mode];p=parent[mode];xyz=np.asarray(s["geo"]["radial"],float)
        lon=np.degrees(np.arctan2(xyz[:,1],xyz[:,0]));lat=np.degrees(np.arcsin(np.clip(xyz[:,2],-1,1)))
        displ=np.linalg.norm((s["u"]-p["u"]).reshape(-1,2),axis=1)
        dz=np.asarray((s["geo"]["z"]-s["geo"]["sea"])-(p["geo"]["z"]-p["geo"]["sea"]),float)
        for ax,vals,title,cmap in ((axes[0,col],displ,"Material displacement since R42 (m)","viridis"),(axes[1,col],dz,"Relative surface elevation change (m)","RdBu_r")):
            scatter=ax.scatter(lon,lat,c=vals,s=1.2,cmap=cmap,rasterized=True)
            ax.set(xlim=(-180,180),ylim=(-90,90),xlabel="Longitude",ylabel="Latitude",title=mode+" — "+title)
            fig.colorbar(scatter,ax=ax,shrink=.75)
    fig.suptitle(f"ARCANA R44 conditional continuum at {r['clock_s']/YEAR:,.6f} years")
    fig.savefig(work/"physical_fields_r44.png",dpi=150)
    plt.close(fig)
    writer.close()
    print("DELIVERY_MANIFEST",len(catalog),"new",r["new_physical_times"],flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("root","work","contract","verified"):p.add_argument(name,type=Path)
    p.add_argument("science_commit")
    a=p.parse_args();main(a.root,a.work,a.contract,a.verified,a.science_commit)
