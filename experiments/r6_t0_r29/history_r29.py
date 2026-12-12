"""Store and verify RAW-FIRST histories for the scoped R29 observations."""
import json
from pathlib import Path
import sys
import shutil

from baseline import PARENT, read, sha, write

from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.provider_run import ExperimentalProviderRun, RunSpec
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.registry import ProviderDescriptor, ProviderRegistry
from arcana_worldsim.r6.state import AuthorityClass, DomainStateEnvelope, SpatialSupport, SupportClass, TimeSupport
from arcana_worldsim.r6.store import HistoryStore

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r26"))
from history import artifact


def ingest(work, store, label, version, grid, cells, resolution, clock, files, report, outcome, causal=()):
    registry = ProviderRegistry()
    engine = ExperimentalProviderRun(registry, store, f"ARCANA_R29_{label}")
    raw_domain = f"{label}_native_evidence"
    spatial = SpatialSupport(grid, tuple(cells), resolution)
    time = TimeSupport(f"R29_{label}_RAW", clock, "SNAPSHOT" if not label.startswith("Exo") else "INTERVAL")
    raw_hash = artifact(files[0]).sha256
    registry.register(ProviderDescriptor(label, raw_domain, version,
        {"raw_identity": {"units": "SHA256", "semantic_role": "native file identity"}},
        grid, spatial.native_resolution, time.support_kind, "RAW-FIRST diagnostic evidence", "FIXTURE_ONLY",
        raw_hash, raw_hash, {"consumers": ("R29_native_audit",), "epochs": (time.time_key,)},
        adapter_id="r28_native_history"))
    specs = {"runtime": artifact(Path(sys.executable)), "dataset": artifact(files[0]),
             "contract": artifact(HERE/"contract.json"), "adapter": artifact(Path(__file__))}
    binding = engine._preflight(RunSpec(label, raw_domain, "R29_native_audit", time, time.time_key,
        0., 0., spatial, ("KNOWN",)*len(cells), (label+" experimental owner",)*len(cells), {"raw_identity": "SHA256"},
        specs, 10, 200000))
    hashes = {str(f.relative_to(work)): artifact(f).sha256 for f in files}
    causal_states = tuple(r["raw_state_id"] for r in causal)
    causal_prov = tuple(r["raw_provenance_id"] for r in causal)
    parent = ProvenanceRecord.create(activity="ARCANA_R29_NATIVE_RAW_CUSTODY",
        input_refs=(specs["contract"].sha256, *causal_states), source_refs=tuple(hashes.values()),
        parent_provenance_ids=causal_prov,
        attributes={"binding": binding, "provider_identity": version, "raw_sha256_by_relative_path": hashes})
    raw = DomainStateEnvelope.create(history_id=engine.history, branch_id=engine.branch, domain=raw_domain,
        time_support=time, spatial_support=spatial, support_class=SupportClass.FIXTURE_ONLY,
        authority_class=AuthorityClass.FIXTURE_ONLY, value={"raw_sha256_by_relative_path": hashes},
        parent_state_ids=causal_states, provenance_ids=(str(parent.record_id),), applicability={"canonical": False})
    store.append_transaction((parent, raw))
    derived_time = TimeSupport(f"R29_{label}_ADJUDICATED", clock, "SNAPSHOT")
    review = ProvenanceRecord.create(activity="ARCANA_R29_NATIVE_INTERPRETATION",
        input_refs=(str(raw.state_id),), source_refs=(artifact(report).sha256,),
        parent_provenance_ids=(str(parent.record_id),), attributes={"physical_authority": "NONE"})
    state = DomainStateEnvelope.create(history_id=engine.history, branch_id=engine.branch, domain=label+"_review",
        time_support=derived_time, spatial_support=spatial, support_class=SupportClass.FIXTURE_ONLY,
        authority_class=AuthorityClass.FIXTURE_ONLY, value=outcome, parent_state_ids=(str(raw.state_id),),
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


def inherited(parent):
    r28=read(parent/"history.json")["branches"]
    r27=read(parent/"parent-R27/history.json")["branches"]
    assert len(r28)==11 and len(r27)==6
    for row in r27.values():
        row.update(cell=row["grid"],owned_cell_count=1)
    return r28, r27


def verify_history(root, report):
    checks = dict(report["branches"])
    for release, receipt in report["inherited"].items():
        rows=read(root/receipt["receipt"])["branches"]
        assert len(rows)==len(receipt["identities"])
        for label,row in rows.items():
            assert row["branch_id"]==receipt["identities"][label]
            if "cell" not in row:
                row.update(cell=row["grid"],owned_cell_count=1)
            checks[release+"_"+label]=row
    verify_store(root/"history-store",checks)
    for row in report["branches"].values():
        for path, digest in row["raw_files"].items():
            assert sha(root/path)==digest


def audit(work):
    parent=next((PARENT/"fair-fresh-restore").iterdir())
    r28,r27=inherited(parent)
    root=work/"history-store"
    shutil.copytree(parent/"history-store",root)
    store=HistoryStore(root)
    rows={}
    run=work/"aspect_native_AMR_bound_1"
    report=work/"aspect_1.json"
    d=read(report)
    native=read(work/"aspect_build_amr/identity.json")
    files=[run/"CASE_SPEC.json",run/"RUN_EXIT.json",run/"input.prm",
           run/"output/r22_0_cells.dat",*sorted((run/"output").glob("R29_*.dat"))]
    rows["ASPECT_AMR_1"]=ingest(work,store,"ASPECT_AMR_1",
        "ASPECT3.2.0-pre+R27Q5+R29:"+native["observer_sha256"],"R29_SHELL_AMR",
        d["owned_cell_ids"],"187 owned mapped hexahedra, Q2/Q1, 13 refined parents","Manufactured Stokes t=0 s",
        files,report,{"verdict":d["verdict"],"uncertainty":"Pressure compatibility and weak traction gates exceeded."},
        (r28["ASPECT_AMR_1"],))
    aquaplanet=[f"T21-L10-gp-{j:02d}-{i:02d}" for j in range(32) for i in range(64)]
    report=work/"exo_attribution.json"
    info=read(report)
    run=work/"exo_attribution"
    files=[run/"RUN_EXIT.json",*sorted((run/"model").glob("r26*.bin")),run/"model/plasim_restart"]
    rows["Exo_attribution"]=ingest(work,store,"Exo_attribution",
        "ExoPlaSim3.4.2+R29-observer:"+sha(work/"exo_build_attribution/identity.json"),
        "R29_EXTERNAL_T21_L10",aquaplanet,"64x32 Gaussian x10","Initializer at absolute step 23200",
        files,report,{"verdict":"CONFIRMED_WET_OVERWRITE","uncertainty":"Direct wet aquaplanet restart only."},
        (r28["Exo_resumed"],r27["Exo_split"]))
    report=work/"exo_corrected.json"
    d=read(report)
    version="ExoPlaSim3.4.2+R27spm+R29:"+d["identity"]["variants"]["traced"]["binary_sha256"]
    for role,clock in (("continuous","23040–23201"),("split","23040–23200"),("resumed","23200–23201")):
        name="Exo_"+role
        run=work/f"exo_{role}_traced"
        files=[run/"model/plasim_status",run/"RUN_EXIT.json",*sorted((run/"model").glob("r26*.bin"))]
        if role=="resumed":
            files.append(run/"model/plasim_restart")
            assert sha(files[-1])==sha(work/"exo_split_traced/model/plasim_status")
        old=r28.get(name,r27.get(name))
        lineage=(old,rows["Exo_attribution"])
        if role=="resumed":
            lineage+=(rows["Exo_split"],)
        rows[name]=ingest(work,store,name,version,"R29_EXTERNAL_T21_L10",aquaplanet,"64x32 Gaussian x10",
                          "Native absolute steps "+clock, files,report,
                          {"verdict":d["verdict"],"uncertainty":"Short external window and exact parent checkpoint."},
                          lineage)
    report=work/"exo_mixed.json"
    d=read(report)
    for role in ("cold","resumed"):
        name="Exo_mixed_"+role
        run=work/f"exo_mixed_{role}_corrected_traced"
        files=[run/"model/plasim_status",run/"RUN_EXIT.json",*sorted((run/"model").glob("r26*.bin"))]
        checkpoint=work/"exo_mixed_cold_corrected_traced/model/plasim_status"
        if role=="resumed":
            local=run/"model/plasim_restart"
            if local.is_file():
                assert sha(local)==sha(checkpoint)
                files.append(local)
            else:
                files.append(checkpoint)
        lineage=(rows["Exo_attribution"],) if role=="cold" else (rows["Exo_mixed_cold"],)
        rows[name]=ingest(work,store,name,version,"R29_MIXED_NATIVE_T21_L10",aquaplanet,
            "64x32 Gaussian x10, 1375 wet / 673 dry points",
            "Native absolute mixed-mask step "+str(d["clocks"][role+"_corrected_traced"]),
            files,report,{"verdict":d["verdict"],"uncertainty":"Endpoint only for mixed restart. Direct writer tested in aquaplanet."},lineage)
    cases=(
        ("Atmosphere_residual","CoolProp7.2.0+R28", "conditional T0 column inventory",
         [next((work/"thermo-provider").glob("*.whl"))],"energy",r28["atmosphere"],
         "Fixed profiles; dry mixture estimate and separate rigorous cap gravity bound."),
        ("Deep_cold_density","Morrison2018+Vinet", "300 K hcp Fe0.8Ni0.1Si0.1 at 150 GPa",
         [work/"property-sources/Morrison2018.pdf"],"deep",r28["Deep_ternary"],
         "Cold density interpolation and marginal parameter sensitivity.")
    )
    for name,version,clock,files,report,old,uncertainty in cases:
        rows[name]=ingest(work,store,name,version,name,[name],"Source-bound experimental comparator",clock,
                           files,work/f"{report}.json",{"uncertainty":uncertainty},(old,))
    verify_store(root,{**rows,**{"R28_"+k:v for k,v in r28.items()},**{"R27_"+k:v for k,v in r27.items()}})
    return {"branches":rows,"inherited":{
        release:{"receipt":path,"identities":{k:v["branch_id"] for k,v in previous.items()}}
        for release,path,previous in (("R28","parent-R28/history.json",r28),
                                      ("R27","parent-R27/history.json",r27))},
        "refinement_anchors":0,"WORLD_HISTORY_advances":0,"M01":0,"canonical":False,
        "distinct_authority":{"mesh_refinement":"Observed local mesh lifecycle",
        "scientific_resolution":"Scope of the provider certificate",
        "checkpoint":"Exact native restart lineage",
        "historical_refinement_anchor":"Requires an admitted dated historical state",
        "causal_replay":"Requires provenance, events, scope and separate authority"}}


if __name__=="__main__":
    work=Path(sys.argv[1])
    write(work/"history.json",audit(work))
