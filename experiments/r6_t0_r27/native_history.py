"""Store and verify RAW-FIRST histories for the admitted R27 diagnostics."""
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


def ingest(work, store, label, version, grid, clock, files, report, outcome, causal=()):
    registry = ProviderRegistry()
    engine = ExperimentalProviderRun(registry, store, f"ARCANA_R27_{label}")
    raw_domain = f"{label}_native_evidence"
    spatial = SpatialSupport(grid, (grid,), "admitted diagnostic fixture")
    time = TimeSupport(f"R27_{label}_RAW", clock, "SNAPSHOT" if label == "ASPECT" else "INTERVAL")
    raw_hash = artifact(files[0]).sha256
    registry.register(ProviderDescriptor(label, raw_domain, version,
        {"raw_identity": {"units": "SHA256", "semantic_role": "native file identity"}},
        grid, spatial.native_resolution, time.support_kind, "RAW-FIRST diagnostic evidence", "FIXTURE_ONLY",
        raw_hash, raw_hash, {"consumers": ("R27_native_audit",), "epochs": (time.time_key,)},
        adapter_id="r27_native_history"))
    specs = {"runtime": artifact(Path(sys.executable)), "dataset": artifact(files[0]),
             "contract": artifact(HERE/"contract.json"), "adapter": artifact(Path(__file__))}
    binding = engine._preflight(RunSpec(label, raw_domain, "R27_native_audit", time, time.time_key,
        0., 0., spatial, ("KNOWN",), (label+" experimental owner",), {"raw_identity": "SHA256"},
        specs, 10, 200000))
    hashes = {str(f.relative_to(work)): artifact(f).sha256 for f in files}
    causal_states = tuple(r["raw_state_id"] for r in causal)
    causal_prov = tuple(r["raw_provenance_id"] for r in causal)
    parent = ProvenanceRecord.create(activity="ARCANA_R27_NATIVE_RAW_CUSTODY",
        input_refs=(specs["contract"].sha256, *causal_states), source_refs=tuple(hashes.values()),
        parent_provenance_ids=causal_prov,
        attributes={"binding": binding, "provider_identity": version, "raw_sha256_by_relative_path": hashes})
    raw = DomainStateEnvelope.create(history_id=engine.history, branch_id=engine.branch, domain=raw_domain,
        time_support=time, spatial_support=spatial, support_class=SupportClass.FIXTURE_ONLY,
        authority_class=AuthorityClass.FIXTURE_ONLY, value={"raw_sha256_by_relative_path": hashes},
        parent_state_ids=causal_states, provenance_ids=(str(parent.record_id),), applicability={"canonical": False})
    store.append_transaction((parent, raw))
    derived_time = TimeSupport(f"R27_{label}_ADJUDICATED", clock, "SNAPSHOT")
    review = ProvenanceRecord.create(activity="ARCANA_R27_NATIVE_INTERPRETATION",
        input_refs=(str(raw.state_id),), source_refs=(artifact(report).sha256,),
        parent_provenance_ids=(str(parent.record_id),), attributes={"physical_authority": "NONE"})
    state = DomainStateEnvelope.create(history_id=engine.history, branch_id=engine.branch, domain=label+"_review",
        time_support=derived_time, spatial_support=spatial, support_class=SupportClass.FIXTURE_ONLY,
        authority_class=AuthorityClass.FIXTURE_ONLY, value=outcome, parent_state_ids=(str(raw.state_id),),
        provenance_ids=(str(review.record_id),), model_derived=True, applicability={"canonical": False})
    store.append_transaction((review, state))
    row = {"history_id": engine.history, "branch_id": engine.branch, "grid": grid, "raw_domain": raw_domain,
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
                 time_key=row[stage+"_time"]["time_key"], cell_id=row["grid"]).state
            if state is None or str(state.state_id) != row[stage+"_state_id"]:
                raise ValueError(f"{label} {stage} history query mismatch")
        lineage = query.lineage(row["derived_state_id"])
        found = {item["state_id"] for item in lineage["state_lineage"]}
        required = {row["derived_state_id"], row["raw_state_id"], *row["parent_states"]}
        if not required <= found or lineage["missing_parent_state_ids"] or query.refinement_candidates(history_id=h, branch_id=b):
            raise ValueError(f"{label} lineage or refinement mismatch")


def audit(work, root):
    root.mkdir()
    store = HistoryStore(root)
    rows = {}
    a, e, n = (work / f"{label}.json" for label in ("aspect", "exo", "nemo"))
    aspect, exo, nemo = [json.loads(p.read_text()) for p in (a, e, n)]
    aw = work/"aspect_native_launch/output"
    afiles = [aw/name for name in ("G46_s0_r0_STATE.dat", "G46_s0_r0_KM.dat", "G46_s0_r0_B.dat",
                                  "R27_Q7_s0_r0_KM.dat", "R27_Q7_s0_r0_B.dat")]
    ai = json.loads((work/"aspect_build/build_identity.json").read_text())
    rows["ASPECT"] = ingest(work, store, "ASPECT", "3.2.0-pre+R27Q5+"+ai["binary"]["core"]["sha256"],
        "R27_UNIFORM_96_CELL", "native manufactured timestep 0", afiles, a, {"verdict": aspect["verdict"]})
    for arm in ("continuous", "split", "resumed"):
        label = "Exo_"+arm
        files = [work/f"exo_{arm}_{kind}"/"model"/name for kind in ("control", "traced")
                 for name in (("plasim_status", "plasim_output") if kind == "control"
                              else ("plasim_status", "plasim_output", "r26_reads.bin", "r26_writes.bin", "r26_trace.bin"))]
        if arm == "resumed":
            files += [work/"exo_resumed_traced/model/plasim_restart"]
            predecessor = work/"exo_split_traced/model/plasim_status"
            if artifact(files[-1]).sha256 != artifact(predecessor).sha256:
                raise ValueError("The resumed input must be the split checkpoint")
        identity = exo["build"]["variants"]["control"]["binary_sha256"]
        rows[label] = ingest(work, store, label, "ExoPlaSim3.4.2+R27+"+identity, "R27_T21_L10",
            "ExoPlaSim absolute step "+str(exo["clock"][arm]), files, e,
            {"instrumentation": exo["instrumentation"], "role": arm},
            (rows["Exo_split"],) if arm == "resumed" else ())
    rows["Exo_corrected"] = ingest(work, store, "Exo_corrected", "ExoPlaSim3.4.2+R27+"+identity,
        "R27_T21_L10", "ExoPlaSim absolute steps 23040–23201", [work/"exo_build/build_identity.json"],
        e, {"segmented": exo["segmented"], "first_remaining": exo["first_remaining_matched_phase"]},
        tuple(rows["Exo_"+name] for name in ("continuous", "split", "resumed")))
    if nemo["verdict"].startswith("PASS"):
        jobs = ("nemo_zero_recovery", "nemo_water", "nemo_solution")
        files = [work/job/name for job in jobs for name in ("native.bin", "forcing.bin", "time.step")]
        rows["NEMO"] = ingest(work, store, "NEMO", "NEMO4.2.0+R27+"+nemo["build"]["binary_sha256"],
            "R27_CLOSED_25M2_COLUMN", "NEMO steps 1–2 at nominal 60 s", files, n, {"verdict": nemo["verdict"]})
    verify_store(root, rows)
    return {"branches": rows, "common_support_regression": "retained R22 fixture in 156 scoped regressions",
            "P3": "BLOCKED_PHYSICAL_ENDPOINT_INVENTORIES", "canonical": False}


if __name__ == "__main__":
    work, root, target = map(Path, sys.argv[1:])
    report = audit(work, root)
    with target.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
