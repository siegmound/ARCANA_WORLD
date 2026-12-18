"""Freeze the ratified reduced continuum continuation before execution."""
from pathlib import Path
import json
import sys
import math
from guard_audit import paths, receipt, CHECKPOINT
from run_r41 import read, ACCEPT, YEAR, MODES
from arcana_g47_archive import sha
from causal_archive import durable_install, json_bytes

def main(audit,out):
    a=read(audit)
    assert a["checkpoint"]==CHECKPOINT and len(a["edge_rows"])==1983
    r42,_=paths("R42","R6_T0_P1R42_20261218_NEW01","r42-fair.tar.zst")
    current=a["clock_s"]
    clock_eps=4*math.ulp(100000*YEAR)
    events=sorted((threshold/edge["source_normal_m_per_year"]*YEAR,edge["boundary_id"],edge["pair"],threshold)
        for edge in a["edge_rows"] if edge["source_normal_m_per_year"]>0 for threshold in (5000.,30000.))
    future=[{"clock_s":t,"boundary_id":k,"pair":p,"threshold_m":th} for t,k,p,th in events if t>current+clock_eps and t<=100000*YEAR]
    current_events=[{"clock_s":current,"boundary_id":k,"pair":p,"threshold_m":th} for t,k,p,th in events if abs(t-current)<=clock_eps]
    assert len(current_events)==1
    parent_contract=read(r42/"campaign/contract.json")
    contract={"schema":"ARCANA_R44_CONDITIONAL_CONTINUUM_V1","decision":"ADMIT_BOUNDED_QUALIFICATION_UNDER_AUTHORIAL_CONDITIONAL_MODEL",
      "authority":"R44 user ratification of finite renewal of external Euler driver and shared Maxwell-plastic continuum, 18 December 2026; conditional physical experiment only",
      "parent_checkpoint":CHECKPOINT,"history_id":a["history_id"],"branch_id":a["branch_id"],"clock_s":current,"target_s":100000*YEAR,"clock_representational_tolerance_s":clock_eps,
      "model":"inherited R42 projected conservative Centennial, fixed SOURCE material-coordinate diffuse Euler reference, single GPE owner, finite compensation reservoir; three viscosity modes",
      "forcing":{"driver":"external prescribed velocity; unchanged exact R42 m.basal_reference; reference Euler field attached to original SOURCE support",
        "renewal":"finite segments ending at next unadjudicated edge threshold or a 1000 Julian-year review, whichever first; renewed only after physical endpoint gate",
        "acceleration_rad_s2":0,"validity":"conditional authorial external driving assumption, not mantle dynamics; reject on geometry, equilibrium, constitutive, phase, energy or event capacity gate",
        "power_W_at_guard":{key:row["driver_power_W"] for key,row in a["branches"].items()}},
      "P03_comparison":{"A":{"selected":True,"equations":"b_dot=K(v-v_driver)-b/tau; Wdot_external=-b dot v_driver; intervals explicitly renewed under gates","evidence":"R42 endpoint energy, virtual work and independently reconstituted memory"},
        "B":{"selected":False,"equations":"Q^T b = -T_external; or proposed I omega_dot=Q^T b+T_external. Q^T D Q is measurable but T_external evolution and driver inertia not bound","torque_feedback_equivalent_surface_speed_m_per_year":{k:v["torque_feedback_equivalent_surface_speed_m_per_year"] for k,v in a["branches"].items()},"reason":"finite compensation is radial mass reservoir; it supplies no lateral exterior torque or driver power law"},
        "C":{"selected":False,"reason":"event-specific weakening, fault friction evolution, melt, localization and discontinuous material transfer remain unknown; Coulomb yield is active without a localization law"}},
      "P09":{"event_kind":"SOURCE_LATENT_ELIGIBILITY_ENVELOPE_CROSSING","law":"E_dot=max(0,source_reference_normal_relative_velocity); initial E retained from R42; no reset; support is original SOURCE edge",
        "threshold_interval_m":[5000.,30000.],"threshold_sampled":False,"weakness":"UNKNOWN","physical_rift_state":None,"topology":"conditional shared material mesh, no discontinuous split or weakening in this experiment",
        "capacity_gate":"all existing mesh edges and incident material owners unchanged; positive oriented spherical faces, no discontinuity, phase margin>0, yield<=1+1e-12, original R42 geometry and step gates; per-edge geometry/strength diagnostics recorded; new topology or unsupported subgrid localization claims not admitted",
        "scope":"coarse intact/deforming continuum conditional branch, cannot decide physical onset or rupture under other constitutive assumptions",
        "current_events":current_events,"known_future_reference_crossings":future},
      "acceptance":ACCEPT,"mode_factors":MODES,"maximum_slab_years":1000,"minimum_slab_years":1/4096,
      "limits":{"wall_s":14400,"trial_cutoff_s":13200,"RAM_bytes":500000000000,"disk_bytes":500000000000,"new_campaign_disk_bytes":180000000000,"workers":6,"threads_per_worker":8,"virtual_memory_worker_bytes":32*2**30},
      "parent_operator_sha256":parent_contract["operator_sha256"],"native_binary_sha256":parent_contract["native_binary_sha256"],"mesh_sha256":a["mesh_sha256"],"guard_audit_sha256":sha(audit),
      "R43S_storage":"full raw restart on significant/forcing/guard/last accepted anchors, bounded causal deltas depth 4, common marker and event log; no history promotion",
      "qualification":"first next-edge step whole versus two half steps; retained original gates, independent postflight and actual restart replay before closure",
      "source_context":["https://doi.org/10.1029/97RG02282","https://doi.org/10.1038/s43017-023-00391-3","https://doi.org/10.1029/2011GC003873"],
      "code_sha256":{p.name:sha(p) for p in Path(__file__).parent.glob("*.py")},"CANON_R_G_SCOPE":"PASS","T0-R-D":"CLOSED_1_OF_8","M01":0,"WORLD_HISTORY_advances":0}
    durable_install(out,json_bytes(contract)+b"\n")
    print("first next guard",future[0]["clock_s"]/YEAR,"current",current/YEAR,"future edges",len(future))
if __name__=="__main__":main(*map(Path,sys.argv[1:]))
