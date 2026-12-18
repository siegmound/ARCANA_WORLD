"""Verify the R37 public extract and its complete local FAIR physical checkpoints."""
from pathlib import Path
import json
import sys
from regimes import CODE,REPO,read,sha,write,baseline,exact_inventory
from verify_physical import audit
from verify_r33 import history

CAMPAIGN="R6_T0_P1R37_20261218_NEW01"
REPORTS=("baseline","regimes","composite_map","elastic_summary","physical_contract","physical_summary",
         "independent_summary","fixture","history","regression")
MEMBERS={name+".json" for name in REPORTS}|{"closure.md","PUBLICATION_SCOPE.md","science_source_sha256.json"}
SOURCE_FILES=("regimes.py","elastic_candidate.py","viscoelastic.py","run_candidate.py",
              "verify_physical.py","composite_map.py","verify_r37.py")


def physical_summary(raw):
    result=read(raw/"physical_result.json")
    fields=("status","scope","T0","T1","T2","history_id","branch_id","timestep_s","final_clock_s",
            "continuous_vs_restart_exact","CANON_R_G_SCOPE","T0_R_D","M01","WORLD_HISTORY_advances")
    report={k:result[k] for k in fields}
    for key in ("T1_report","T2_report"):
        report[key]={k:result[key][k] for k in ("midpoint_iterations","halving","uncertainty_stress_relative",
               "parent_energy_relative","central_energy_relative","force_relative","torque_relative","mass_error_kg",
               "T_change_max_K","log_rate_drift_bound","stress_change_relative","reference_frame_work_J","external_basal_dissipation_J")}
    report["checkpoint_state_sha256"]={k:sha(raw/(k+".json")) for k in ("T0","T1","T2")}
    return report


def independent_summary(report):
    return {k:report[k] for k in ("verdict","T0","T1","T2","history_lineage","per_step","continuous_vs_restart_exact","world_history_advanced","scope")}


def public(root):
    inventory=exact_inventory(root)
    assert inventory["files"]==len(MEMBERS)
    assert set(read(root/"MANIFEST.json")["files"])==MEMBERS
    sources=read(root/"science_source_sha256.json")
    assert set(sources)=={str((CODE/name).relative_to(REPO)) for name in SOURCE_FILES}
    for name,digest in sources.items():
        assert sha(REPO/name)==digest
    return inventory


def replay(root,raw,out):
    inventory=public(root)
    exact_inventory(raw)
    out.mkdir()
    reproduced=audit(raw)
    write(out/"physical_independent.json",reproduced)
    assert sha(out/"physical_independent.json")==sha(raw/"physical_independent.json")
    assert independent_summary(reproduced)==read(root/"independent_summary.json")
    assert physical_summary(raw)==read(root/"physical_summary.json")
    assert baseline()==read(root/"baseline.json")
    inherited=history()
    observed=read(root/"history.json")
    assert all(observed[k]==v for k,v in inherited.items())
    assert observed["new_history_id"]==read(root/"physical_summary.json")["history_id"]
    assert reproduced["history_lineage"]=="PASS" and observed["new_checkpoint_count"]==3
    for name in ("regimes","composite_map","physical_contract","fixture","history"):
        assert sha(root/(name+".json"))==sha(raw/(name+".json"))
    for name in SOURCE_FILES:
        assert sha(raw/"source_snapshot"/name)==sha(CODE/name)
    result={"inventory":inventory,"physical_T2_independent_reproduced":True,"physical_report_byte_identical":True,
            "inherited_histories":44,"new_regional_histories":1,"new_checkpoint_count":3,"canonical":False,
            "continuous_vs_restart_exact":True,"physical_T2":reproduced["T2"]}
    write(out/"receipt.json",result)
    return result


if __name__=="__main__":
    root=Path(sys.argv[1])
    print(json.dumps(public(root) if len(sys.argv)==2 else replay(root,Path(sys.argv[2]),Path(sys.argv[3])),indent=2))
