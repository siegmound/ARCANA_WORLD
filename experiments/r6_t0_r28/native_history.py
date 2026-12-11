"""Store and verify RAW-FIRST histories for the scoped R28 observations."""
import json
from pathlib import Path
import sys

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
    engine = ExperimentalProviderRun(registry, store, f"ARCANA_R28_{label}")
    raw_domain = f"{label}_native_evidence"
    spatial = SpatialSupport(grid, tuple(cells), resolution)
    time = TimeSupport(f"R28_{label}_RAW", clock, "SNAPSHOT" if not label.startswith("Exo") else "INTERVAL")
    raw_hash = artifact(files[0]).sha256
    registry.register(ProviderDescriptor(label, raw_domain, version,
        {"raw_identity": {"units": "SHA256", "semantic_role": "native file identity"}},
        grid, spatial.native_resolution, time.support_kind, "RAW-FIRST diagnostic evidence", "FIXTURE_ONLY",
        raw_hash, raw_hash, {"consumers": ("R28_native_audit",), "epochs": (time.time_key,)},
        adapter_id="r28_native_history"))
    specs = {"runtime": artifact(Path(sys.executable)), "dataset": artifact(files[0]),
             "contract": artifact(HERE/"contract.json"), "adapter": artifact(Path(__file__))}
    binding = engine._preflight(RunSpec(label, raw_domain, "R28_native_audit", time, time.time_key,
        0., 0., spatial, ("KNOWN",)*len(cells), (label+" experimental owner",)*len(cells), {"raw_identity": "SHA256"},
        specs, 10, 200000))
    hashes = {str(f.relative_to(work)): artifact(f).sha256 for f in files}
    causal_states = tuple(r["raw_state_id"] for r in causal)
    causal_prov = tuple(r["raw_provenance_id"] for r in causal)
    parent = ProvenanceRecord.create(activity="ARCANA_R28_NATIVE_RAW_CUSTODY",
        input_refs=(specs["contract"].sha256, *causal_states), source_refs=tuple(hashes.values()),
        parent_provenance_ids=causal_prov,
        attributes={"binding": binding, "provider_identity": version, "raw_sha256_by_relative_path": hashes})
    raw = DomainStateEnvelope.create(history_id=engine.history, branch_id=engine.branch, domain=raw_domain,
        time_support=time, spatial_support=spatial, support_class=SupportClass.FIXTURE_ONLY,
        authority_class=AuthorityClass.FIXTURE_ONLY, value={"raw_sha256_by_relative_path": hashes},
        parent_state_ids=causal_states, provenance_ids=(str(parent.record_id),), applicability={"canonical": False})
    store.append_transaction((parent, raw))
    derived_time = TimeSupport(f"R28_{label}_ADJUDICATED", clock, "SNAPSHOT")
    review = ProvenanceRecord.create(activity="ARCANA_R28_NATIVE_INTERPRETATION",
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


def verify_store(root, rows):
    query = HistoryQueryService(HistoryStore(root))
    for label, row in rows.items():
        h, b = row["history_id"], row["branch_id"]
        for stage in ("raw", "derived"):
            state = query.state_at(history_id=h, branch_id=b, domain=row[stage+"_domain"],
                 time_key=row[stage+"_time"]["time_key"], cell_id=row["cell"]).state
            if state is None or str(state.state_id) != row[stage+"_state_id"]:
                raise ValueError(f"{label} {stage} history query mismatch")
        resolution = query.available_resolution(history_id=h, branch_id=b, region_cell_ids=(row["cell"],))
        if resolution["status"]!="AVAILABLE" or resolution["cell_count"]!=row["owned_cell_count"]:
            raise ValueError(f"{label} incorrect scope discovery")
        row["resolution_result"]=resolution
        lineage = query.lineage(row["derived_state_id"])
        found = {item["state_id"] for item in lineage["state_lineage"]}
        required = {row["derived_state_id"], row["raw_state_id"], *row["parent_states"]}
        if not required <= found or lineage["missing_parent_state_ids"] or query.refinement_candidates(history_id=h, branch_id=b):
            raise ValueError(f"{label} lineage or refinement mismatch")


def audit(work, root):
    import shutil
    from baseline import PARENT
    [parent] = list((work/"parent-fair").iterdir())
    prior = json.loads((parent/"history.json").read_text())
    shutil.copytree(parent/"history-store", root)
    store = HistoryStore(root)
    rows = {}
    for case in ("uniform_1", "uniform_2", "uniform_4", "uniform_8", "AMR_1"):
        run=work/f"aspect_native_{case}"
        report=work/("aspect_AMR_gate_1.json" if case=="AMR_1" else f"aspect_{case}.json")
        d=json.loads(report.read_text())
        spec=json.loads((run/"CASE_SPEC.json").read_text())
        files = [run/"CASE_SPEC.json", run/"input.prm", run/"STDOUT.txt", run/"RUN_EXIT.json"]
        for rank in range(d["ranks"]):
            files.extend(run/"output"/f"G46_s{d['step']}_r{rank}_{suffix}.dat"
                          for suffix in ("STATE","C","H","BASIS","ACTION"))
        rows["ASPECT_"+case]=ingest(work,store,"ASPECT_"+case,
            "ASPECT3.2.0-pre+R27Q5+"+spec["pinned_binaries"]["core"],"R28_SHELL_"+case.split("_")[0],
            d["owned_cell_ids"], f"native {d['owned_cells']} owned mapped hexahedra, Q2/Q1",
            "manufactured ASPECT t=0 s, static Stokes",files,report,
            {"verdict":d["verdict"],"uncertainty":"mapped quadrature, discretization and MPI reduction scale",
             "cells":d["owned_cells"],"rank":d["ranks"]}, (prior["branches"]["ASPECT"],))

    report=work/"exo_attributed.json"
    d=json.loads(report.read_text())
    cells=[f"T21-L10-gp-{j:02d}-{i:02d}" for j in range(32) for i in range(64)]
    for role in ("continuous","resumed"):
        label="Exo_"+role
        files=[work/f"exo_{role}/model"/f for f in ("r26_r28_diabatic.bin","plasim_restart","plasim_status")]
        prior_role=prior["branches"][label]
        causal=(prior_role, prior["branches"]["Exo_split"]) if role=="resumed" else (prior_role,)
        if role=="resumed":
            checkpoint=parent/"exo_split_control/model/plasim_status"
            if artifact(checkpoint).sha256!=artifact(files[1]).sha256:
                raise ValueError("Restored split checkpoint lineage changed")
        rows[label]=ingest(work,store,label,"ExoPlaSim3.4.2+R28+"+d["build"]["after"],
                "R28_EXTERNAL_T21_L10",cells,"T21 L10, 64x32 Gaussian physical-space output",
                "native absolute steps "+str(d["clocks"][role])+", paired trace at 23200",files,report,
                {"verdict":d["verdict"],"role":role,"uncertainty":"short-window external diagnostic"},causal)
    rows["Exo_corrected"]=ingest(work,store,"Exo_corrected","ExoPlaSim3.4.2+R28+"+d["build"]["after"],
        "R28_EXTERNAL_T21_L10",cells,"matched surface and diabatic subcycle, T21 L10",
        "absolute step 23200 diabatic interval",[work/"exo_build_recovered/identity.json"],report,
        {"verdict":"MATCHED_TRACE_SEGMENTED_FAIL_RETAINED","first_input":"drhs","uncertainty":"initializer memory not probed inside landini"},
        (rows["Exo_continuous"],rows["Exo_resumed"],prior["branches"]["Exo_split"],prior["branches"]["Exo_corrected"]))
    cases=[("NEMO_manufactured_B","GSW3.6.23+standalone", ["closed-column-25m2"],"25 m² x three layers",
            "manufacturer elapsed 0–60 s", [work/"component_raw.json"], "component_mass.json",
            "PASS_MANUFACTURED_DOUBLE_ENTRY_ONLY",(prior["branches"]["NEMO"],)),
           ("atmosphere","NASA9+pair-cross-virials", ["R25-atmospheric-column-dossiers"],
            "18 inherited analytic columns","conditional T0 phase inventory",
            [work/"sources/nasa-thermo.inp",work/"sources/Harvey-Huang.pdf",work/"sources/Wheatley-Harvey.pdf"],
            "atmosphere.json","PARTIAL_COMPOSITION_AWARE_CROSS_SECOND_VIRIAL",()),
           ("Deep_ternary","CaltechDATA567vt-vmp89-visible-solidus",["Fe0.8Ni0.1Si0.1-source-point"],
            "phase onset at 150 GPa","static laser heating fit",[work/"sources/core-XRD.zip"],
            "deep.json","PARTIAL_SOLIDUS_ONLY",())]
    for label,version,cells,res,clock,files,report,verdict,causal in cases:
        rows[label]=ingest(work,store,label,version,label,cells,res,clock,files,work/report,
            {"verdict":verdict,"uncertainty":"Scope and missing observations in the associated scientific report."},causal)
    verify_store(root,rows)
    return {"branches":rows,"inherited_R27_branches":list(prior["branches"]),"common_support":"R22 recheck",
            "P3":"BLOCKED_PHYSICAL_ENDPOINT_INVENTORIES","canonical":False}


if __name__=="__main__":
    work,root,out=map(Path,sys.argv[1:])
    report=audit(work,root)
    with out.open("x") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write("\n")
