"""Register R26 manufactured and external diagnostic evidence on separate histories."""
import json
from pathlib import Path
import sys

from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.provider_run import ExperimentalProviderRun, RunSpec
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.registry import ProviderDescriptor, ProviderRegistry
from arcana_worldsim.r6.state import AuthorityClass, DomainStateEnvelope, SpatialSupport, SupportClass, TimeSupport
from arcana_worldsim.r6.store import HistoryStore
from history import artifact, HERE


def archive(work, output, label, version, grid, resolution, inputs, report, outcome):
    registry = ProviderRegistry()
    store = HistoryStore(output)
    engine = ExperimentalProviderRun(registry, store, f"ARCANA_R26_{label}")
    raw_product = f"{label}_native_evidence"
    raw_hash = artifact(inputs[0]).sha256
    spatial = SpatialSupport(grid, (grid,), resolution)
    time = TimeSupport(f"R26_{label}_RAW", "native manufactured timestep" if label == "ASPECT"
                       else "ExoPlaSim absolute steps 23040–23201", "SNAPSHOT" if label == "ASPECT" else "INTERVAL")
    registry.register(ProviderDescriptor(
        label, raw_product, version, {"raw_identity": {"units": "SHA256", "semantic_role": "native file identity"}},
        grid, resolution, time.support_kind, "RAW-FIRST diagnostic evidence", "FIXTURE_ONLY",
        raw_hash, raw_hash, {"consumers": ("R26_native_audit",), "epochs": (time.time_key,)},
        adapter_id="r26_native_history"))
    specs = {"runtime": artifact(Path(sys.executable)), "dataset": artifact(inputs[0]),
             "contract": artifact(HERE / "native_contract.json"), "adapter": artifact(HERE / "native_history.py")}
    spec = RunSpec(label, raw_product, "R26_native_audit", time, time.time_key, 0., 0.,
                   spatial, ("KNOWN",), (label + " experimental owner",), {"raw_identity": "SHA256"},
                   specs, 10, 200000)
    binding = engine._preflight(spec)
    raw_files = {str(path.relative_to(work)): artifact(path).sha256 for path in inputs}
    parent_prov = ProvenanceRecord.create(
        activity="ARCANA_R26_NATIVE_RAW_CUSTODY", input_refs=(specs["contract"].sha256,),
        source_refs=tuple(raw_files.values()), attributes={"binding": binding,
            "native_provider_identity": version, "raw_sha256_by_relative_path": raw_files, "canonical": False})
    raw = DomainStateEnvelope.create(
        history_id=engine.history, branch_id=engine.branch, domain=raw_product, time_support=time,
        spatial_support=spatial, support_class=SupportClass.FIXTURE_ONLY, authority_class=AuthorityClass.FIXTURE_ONLY,
        value={"raw_sha256_by_relative_path": raw_files}, provenance_ids=(str(parent_prov.record_id),),
        applicability={"canonical": False, "native_scope": grid})
    store.append_transaction((parent_prov, raw))
    derived_time = TimeSupport(f"R26_{label}_ADJUDICATED", time.coordinate_system, "SNAPSHOT")
    prov = ProvenanceRecord.create(
        activity="ARCANA_R26_NATIVE_INTERPRETATION", input_refs=(str(raw.state_id),),
        source_refs=(artifact(report).sha256,), parent_provenance_ids=(str(parent_prov.record_id),),
        attributes={"canonical": False, "physical_authority": "NONE"})
    state = DomainStateEnvelope.create(
        history_id=engine.history, branch_id=engine.branch, domain=label + "_native_review",
        time_support=derived_time, spatial_support=spatial,
        support_class=SupportClass.FIXTURE_ONLY, authority_class=AuthorityClass.FIXTURE_ONLY,
        value=outcome, parent_state_ids=(str(raw.state_id),), provenance_ids=(str(prov.record_id),),
        model_derived=True, applicability={"canonical": False})
    store.append_transaction((prov, state))
    query = HistoryQueryService(HistoryStore(output))
    result = query.state_at(history_id=engine.history, branch_id=engine.branch, domain=state.domain,
                            time_key=derived_time.time_key, cell_id=grid)
    lineage = [item["state_id"] for item in query.lineage(str(state.state_id))["state_lineage"]]
    if (result.state is None or str(result.state.state_id) != str(state.state_id)
            or set(lineage) != {str(raw.state_id), str(state.state_id)}
            or query.refinement_candidates(history_id=engine.history, branch_id=engine.branch)):
        raise ValueError("Historical query, lineage or authority mismatch")
    return {"raw_state_id": str(raw.state_id), "derived_state_id": str(state.state_id),
            "lineage": lineage, "raw_files": raw_files, "query": "PASS", "canonical": False,
            "raw_time": time.to_dict(), "derived_time": derived_time.to_dict(),
            "refinement_admitted": False, "history_id": engine.history}


def audit(work, root):
    root.mkdir()
    ar = work / "aspect_cert.json"
    er = work / "exo_attribution.json"
    a, e = (json.loads(p.read_text()) for p in (ar, er))
    aout = work / "aspect_native/output"
    afiles = [aout / n for n in ("G46_s0_r0_STATE.dat", "G46_s0_r0_C.dat", "G45_s0_r0_FACES.dat",
                                 "G46_s0_r0_BOUNDARY.dat", "r23_cycle_1_state.dat", "r22_0_cells.dat")]
    afiles.append(work / "aspect_cert_final_vectors.npz")
    efiles = [work / f"exo_{arm}_{kind}/model/{name}" for arm in ("continuous", "resumed")
              for kind in ("control", "traced")
              for name in (("plasim_status", "plasim_output") if kind == "control"
                           else ("plasim_status", "plasim_output", "r26_reads.bin", "r26_writes.bin", "r26_trace.bin"))]
    return {
        "ASPECT": archive(work, root / "aspect", "ASPECT", "3.2.0-pre+30eb77ee", "R26_UNIFORM_96_CELL",
                          "Q2/Q1 uniform one rank", afiles, ar, {"verdict": a["verdict"], "time": 0.}),
        "ExoPlaSim": archive(work, root / "exoplasim", "ExoPlaSim", "3.4.2+" + e["build"]["binary_sha256"],
                             "R26_EXTERNAL_T21_L10", "T21/L10 external spectral and native restart",
                             efiles, er, {"instrumentation": e["control_equivalence"],
                                          "first_divergent_phase": e["first_comparable_phase_over_gate"],
                                          "cause": e["attribution"]}),
        "common_support_physical_admission": "BLOCKED",
    }


if __name__ == "__main__":
    work, root, target = map(Path, sys.argv[1:])
    report = audit(work, root)
    with target.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
