"""Store and verify RAW-FIRST histories for the scoped R30 observations."""
from pathlib import Path
import sys
import shutil

from identity import CODE as HERE, FAIR, WORK, read, sha, write

from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.provider_run import ExperimentalProviderRun, RunSpec
from arcana_worldsim.r6.registry import ProviderDescriptor, ProviderRegistry
from arcana_worldsim.r6.state import AuthorityClass, DomainStateEnvelope, SpatialSupport, SupportClass, TimeSupport
from arcana_worldsim.r6.store import HistoryStore

sys.path.insert(0, str(HERE.parent / "r6_t0_r26"))
from history import artifact


def ingest(work, store, label, version, grid, cells, resolution, clock, files, report, outcome, causal=()):
    registry = ProviderRegistry()
    engine = ExperimentalProviderRun(registry, store, f"ARCANA_R30_{label}")
    raw_domain = f"{label}_native_evidence"
    spatial = SpatialSupport(grid, tuple(cells), resolution)
    time = TimeSupport(f"R30_{label}_RAW", clock, "INTERVAL" if label.startswith("Exo") else "SNAPSHOT")
    raw_hash = artifact(files[0]).sha256
    registry.register(ProviderDescriptor(label, raw_domain, version,
        {"raw_identity": {"units": "SHA256", "semantic_role": "native file identity"}},
        grid, spatial.native_resolution, time.support_kind, "RAW-FIRST diagnostic evidence", "FIXTURE_ONLY",
        raw_hash, raw_hash, {"consumers": ("R30_native_audit",), "epochs": (time.time_key,)},
        adapter_id="r30_native_history"))
    specs = {"runtime": artifact(Path(sys.executable)), "dataset": artifact(files[0]),
             "contract": artifact(HERE/"contract.json"), "adapter": artifact(Path(__file__))}
    binding = engine._preflight(RunSpec(label, raw_domain, "R30_native_audit", time, time.time_key,
        0., 0., spatial, ("KNOWN",)*len(cells), (label+" experimental owner",)*len(cells), {"raw_identity": "SHA256"},
        specs, 10, 200000))
    hashes = {str(f.relative_to(work)): artifact(f).sha256 for f in files}
    causal_states = tuple(r["raw_state_id"] for r in causal)
    causal_prov = tuple(r["raw_provenance_id"] for r in causal)
    parent = ProvenanceRecord.create(activity="ARCANA_R30_NATIVE_RAW_CUSTODY",
        input_refs=(specs["contract"].sha256, *causal_states), source_refs=tuple(hashes.values()),
        parent_provenance_ids=causal_prov,
        attributes={"binding": binding, "provider_identity": version, "raw_sha256_by_relative_path": hashes})
    raw = DomainStateEnvelope.create(history_id=engine.history, branch_id=engine.branch, domain=raw_domain,
        time_support=time, spatial_support=spatial, support_class=SupportClass.FIXTURE_ONLY,
        authority_class=AuthorityClass.FIXTURE_ONLY, value={"raw_sha256_by_relative_path": hashes},
        parent_state_ids=causal_states, provenance_ids=(str(parent.record_id),), applicability={"canonical": False})
    store.append_transaction((parent, raw))
    derived_time = TimeSupport(f"R30_{label}_ADJUDICATED", clock, time.support_kind)
    review = ProvenanceRecord.create(activity="ARCANA_R30_NATIVE_INTERPRETATION",
        input_refs=(str(raw.state_id),), source_refs=(artifact(report).sha256,),
        parent_provenance_ids=(str(parent.record_id),), attributes={"physical_authority": "NONE"})
    state = DomainStateEnvelope.create(history_id=engine.history, branch_id=engine.branch, domain=label+"_review",
        time_support=derived_time, spatial_support=spatial, support_class=SupportClass.FIXTURE_ONLY,
        authority_class=AuthorityClass.FIXTURE_ONLY, value=outcome, parent_state_ids=(str(raw.state_id),), uncertainty={"scientific":outcome["uncertainty"]},
        provenance_ids=(str(review.record_id),), model_derived=True, applicability={"canonical": False})
    store.append_transaction((review, state))
    row = {"history_id": engine.history, "branch_id": engine.branch, "grid": grid, "cell": cells[0], "owned_cell_count": len(cells), "raw_domain": raw_domain,
           "derived_domain": state.domain, "raw_state_id": str(raw.state_id), "derived_state_id": str(state.state_id),
           "raw_provenance_id": str(parent.record_id), "raw_time": time.to_dict(), "derived_time": derived_time.to_dict(),
           "raw_files": hashes, "parent_states": causal_states, "provider_identity": version,
           "outcome": outcome, "query": "PASS", "refinement_admitted": False}
    return row


sys.path.insert(0,str(HERE.parent/"r6_t0_r28"))
from native_history import verify_store


def verify_history(root, reports, verify_native_hashes=True):
    query_rows=dict(reports["branches"])
    for release,custody in reports["inherited"].items():
        rows=read(root/custody["relative_index"])["branches"]
        assert {k:v["branch_id"] for k,v in rows.items()}==custody["identities"]
        for label,row in rows.items():
            row.setdefault("cell",row["grid"])
            row.setdefault("owned_cell_count",1)
            query_rows[release+"_"+label]=row
    verify_store(root/"history-store",query_rows)
    if verify_native_hashes:
        for row in reports["branches"].values():
            for name,digest in row["raw_files"].items():
                assert sha(root/name)==digest


def main(work):
    refs={"R29":FAIR/"history.json","R28":FAIR/"parent-R28/history.json","R27":FAIR/"parent-R27/history.json"}
    prior={k:read(v)["branches"] for k,v in refs.items()}
    assert len(prior["R29"])==9 and len(prior["R28"])==11 and len(prior["R27"])==6
    root=work/"history-store"
    shutil.copytree(FAIR/"history-store",root)
    store=HistoryStore(root)
    rows={}
    cells=[f"T21-L10-gp-{j:02d}-{i:02d}" for j in range(32) for i in range(64)]
    path=work/"adaptive.json"
    d=read(path)
    before=read(FAIR/"aspect_1.json")
    rows["ASPECT_attribution"]=ingest(work,store,"ASPECT_attribution","ASPECT3.2.0-pre+R29+R30-offline",
        "R29_SHELL_AMR",before["owned_cell_ids"],"187 mapped hexahedra, 180 interface pairs","Manufactured t=0 s",
        [work/"baseline.json"],path,{"verdict":d["verdict"],"uncertainty":"Per-face geometry and projected weak balance; matrix and interface fail."},
        (prior["R29"]["ASPECT_AMR_1"],))
    case=work/"transfer_coupon"
    report=case/"report.json"
    rows["ASPECT_coupon"]=ingest(work,store,"ASPECT_coupon","deal.II+R29:"+read(report)["build"]["binary_sha256"],
        "UNIT_CUBE_TRANSFER",["unit-cube-polynomial-support"],
        "36 mapped active cells, one observed aggregate support","Manufactured pre/post transfer; elapsed time not defined",
        [case/"native.txt",case/"RUN_EXIT.json",work/"transfer_loader_preflight/preflight.json"],report,
        {"verdict":read(report)["verdict"],"uncertainty":"Exact target fields and unit-cube support only."},
        (prior["R29"]["ASPECT_AMR_1"],))
    annual=work/"temporal_annual.json"
    semi=work/"temporal_semiannual.json"
    roles=["continuous","annual1","annual2"]
    roles.extend(f"semi{i}" for i in range(1,5) if (work/f"temporal_semi{i}/endpoint.bin").is_file())
    for arm in roles:
        anterior={"annual2":"annual1","semi2":"semi1","semi3":"semi2","semi4":"semi3"}.get(arm)
        case=work/f"temporal_{arm}"
        spec=read(case/"CASE_SPEC.json")
        report=semi if arm.startswith("semi") else annual
        lineage=(rows["Exo_"+anterior],) if anterior else (prior["R29"]["Exo_continuous"],prior["R27"]["Exo_split"])
        native=read(report)
        rows["Exo_"+arm]=ingest(work,store,"Exo_"+arm,"ExoPlaSim3.4.2+spm+drhs:"+spec["binary_sha256"],
            "R29_EXTERNAL_T21_L10",cells,"64x32 Gaussian x10",
            "Native absolute steps "+"–".join(map(str,spec["native_steps"])),
            [case/"initial.bin",case/"endpoint.bin",case/"CASE_SPEC.json",case/"RUN_EXIT.json"],
            report,{"verdict":native["verdict"] if arm!="continuous" else "CONTINUOUS_REFERENCE",
                     "uncertainty":"External T21 equality at tested temporal supports; global conservation independent."},lineage)
    path=work/"budgets.json"
    case=work/"budget_trace_annual1"
    rows["Exo_budget"]=ingest(work,store,"Exo_budget","ExoPlaSim3.4.2+R30-observer:"+read(case/"CASE_SPEC.json")["binary_sha256"],
        "R29_EXTERNAL_T21_L10",cells,"64x32 Gaussian x10","Native stage samples 23040–23200",
        [case/"model/r30_budget.bin",case/"CASE_SPEC.json",case/"RUN_EXIT.json"],path,
        {"verdict":read(path)["verdict"],"uncertainty":"Whole-system water and energy remain unbounded."},(rows["Exo_annual1"],))
    path=work/"climate.json"
    rows["Climate_mapping"]=ingest(work,store,"Climate_mapping","SOURCE+G43+R30 clipped Gaussian footprints",
        "R30_SOURCE_T21_STATIC",cells,"64x32 Gaussian owned intersections","SOURCE candidate 210 Ma before reference",
        [work/"source_mapping.npz"],path,{"verdict":read(path)["horizontal"]["verdict"],"uncertainty":"Edge clipping convergence; no dated forcing."})
    path=work/"properties.json"
    rows["Deep_thermal"]=ingest(work,store,"Deep_thermal","Dobrosavljevic 2022 Table S2",
        "CORE_FE_NI_SI",["hcp-Fe0.8Ni0.1Si0.1"],"Subsolidus exact-alloy P-T local comparator","60 GPa 1500 K",
        [work/"property_sources/core-supplement.docx"],path,
        {"verdict":"PARTIAL_SUBSOLIDUS_EOS_COMPARATOR","uncertainty":"Table-derived. High-temperature coexistence and covariance unbound."},
        (prior["R29"]["Deep_cold_density"],))
    inher={}
    for release,path in refs.items():
        name=f"parent-{release}/history.json"
        destination=work/name
        destination.parent.mkdir(exist_ok=True)
        shutil.copyfile(path,destination)
        inher[release]={"identities":{k:v["branch_id"] for k,v in prior[release].items()},"relative_index":name,"index_sha256":sha(path)}
    report={"branches":rows,"inherited":inher,"R29_history_and_raw_custody":"Restore against parent manifest and paths",
            "refinement_anchors":0,"WORLD_HISTORY_advances":0,"M01":0,"canonical":False,
            "history_roles":{"checkpoint":"Source-bound native serializer","temporal_parity":"Observed supported comparison",
                "budgets":"Independent laws and accounting","geometric_mesh_refinement":"Experimental topology",
                "historical_refinement":"Requires separately admitted dated scope and causal replay"}}
    verify_history(work,report)
    write(work/"history.json",report)


if __name__=="__main__":
    main(WORK)
