"""Bind new GSW evidence and derived datum snapshots in the existing R6 history."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.provider_run import Artifact, ExperimentalProviderRun, RunSpec
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.registry import ProviderDescriptor, ProviderRegistry
from arcana_worldsim.r6.state import (AuthorityClass, DomainStateEnvelope, SpatialSupport,
                                      SupportClass, TimeSupport)
from arcana_worldsim.r6.store import HistoryStore

HERE = Path(__file__).resolve().parent


def artifact(path):
    with path.open("rb") as stream:
        return Artifact(path, hashlib.file_digest(stream, "sha256").hexdigest())


def audit(raw_file, analysis_file, candidate_file, output_root):
    raw = json.loads(raw_file.read_text())
    analysis = json.loads(analysis_file.read_text())
    raw_artifact = artifact(raw_file)
    analysis_artifact = artifact(analysis_file)
    if analysis["scope_certificate_sha256"] != raw_artifact.sha256:
        raise ValueError("Derived evidence has a different property parent")
    cells = tuple(row["candidate_id"] for row in raw["hydrostatic_strip"])
    bracket = analysis["shoreline_bracket_m"]
    roots = {r["candidate_id"]: r["ocean"]["datum_m"] for r in analysis["rows"]
             if r["ocean_status"] == "PASS_R26_CONDITIONAL_LIQUID_STOCK_DATUM"}
    if not set(roots) <= set(cells):
        raise ValueError("Unexpected root support")
    registry = ProviderRegistry()
    store = HistoryStore(output_root)
    engine = ExperimentalProviderRun(registry, store, "ARCANA_R26_GSW_STATIC")
    space = SpatialSupport("R25_DIAGNOSTIC_DOSSIERS", cells, "R11 fixed-owner integrated support")
    raw_time = TimeSupport("R26_PROPERTY_OBSERVATION", "experiment phase", "SNAPSHOT")
    derived_time = TimeSupport("R26_CONDITIONAL_T0_DATUM", "experiment phase", "SNAPSHOT")
    units = {"strip_thickness": "m"}
    registry.register(ProviderDescriptor(
        "GSW", "low_pressure_property_scope", "3.6.23",
        {"strip_thickness": {"units": "m", "semantic_role": "checked hydrostatic thickness"}},
        space.grid_id, space.native_resolution, "SNAPSHOT", "Reference-composition EOS scope",
        "FIXTURE_ONLY", raw_artifact.sha256, raw_artifact.sha256,
        {"consumers": ("scope_audit",), "epochs": (raw_time.time_key,)},
        adapter_id="r26_gsw_scope"))
    specs = {"runtime": artifact(Path(sys.executable)), "dataset": raw_artifact,
             "contract": artifact(HERE / "contract.json"), "adapter": artifact(HERE / "gsw_scope.py")}
    spec = RunSpec("GSW", "low_pressure_property_scope", "scope_audit", raw_time,
                   raw_time.time_key, 0., 0., space, ("KNOWN",) * len(cells),
                   ("diagnostic SOURCE wet aggregate",) * len(cells), units, specs, 10, 100000)
    binding = engine._preflight(spec)  # Already acquired bytes. This path launches no provider.
    provenance = ProvenanceRecord.create(
        activity="GSW_R26_RAW_FIRST_PROPERTY_EVIDENCE",
        input_refs=(artifact(candidate_file).sha256,), source_refs=(raw_artifact.sha256,),
        attributes={"binding": binding, "raw_sha256": raw_artifact.sha256})
    state = DomainStateEnvelope.create(
        history_id=engine.history, branch_id=engine.branch, domain=spec.product,
        time_support=raw_time, spatial_support=space, support_class=SupportClass.FIXTURE_ONLY,
        authority_class=AuthorityClass.FIXTURE_ONLY,
        value={"raw_sha256": raw_artifact.sha256,
               "strip_thickness_m": [x["thickness_m"] for x in raw["hydrostatic_strip"]]},
        provenance_ids=(str(provenance.record_id),), applicability={"canonical": False})
    store.append_transaction((provenance, state))
    parent = str(state.state_id)
    derived_prov = ProvenanceRecord.create(
        activity="R26_CONDITIONAL_FIXED_OWNER_DATUM", input_refs=(parent,),
        source_refs=(analysis_artifact.sha256,), parent_provenance_ids=(str(provenance.record_id),),
        attributes={"energy_admission": "BLOCKED", "canonical": False})
    derived = DomainStateEnvelope.create(
        history_id=engine.history, branch_id=engine.branch, domain="conditional_ocean_datum",
        time_support=derived_time, spatial_support=space, support_class=SupportClass.FIXTURE_ONLY,
        authority_class=AuthorityClass.FIXTURE_ONLY, value={"datum_m_by_candidate": roots, "bracket_m": bracket},
        parent_state_ids=(parent,), provenance_ids=(str(derived_prov.record_id),), model_derived=True,
        applicability={"canonical": False, "validity": "REFERENCE_COMPOSITION_FIXED_OWNERS_ONLY"})
    store.append_transaction((derived_prov, derived))
    store = HistoryStore(output_root)
    query = HistoryQueryService(store)
    derived_id = str(derived.state_id)
    found = query.state_at(history_id=engine.history, branch_id=engine.branch, domain=derived.domain,
                           time_key=derived_time.time_key, cell_id=cells[0])
    lineage = [item["state_id"] for item in query.lineage(derived_id)["state_lineage"]]
    if found.state is None or str(found.state.state_id) != derived_id or set(lineage) != {parent, derived_id}:
        raise ValueError("Historical readback or lineage mismatch")
    if query.refinement_candidates(history_id=engine.history, branch_id=engine.branch):
        raise ValueError("Unbound refinement claim")
    return {"raw_sha256": raw_artifact.sha256, "analysis_sha256": analysis_artifact.sha256,
            "raw_state_id": parent, "derived_state_id": derived_id, "lineage": lineage,
            "raw_time": raw_time.to_dict(), "derived_time": derived_time.to_dict(),
            "history_id": engine.history, "branch_id": engine.branch,
            "state_at": "PASS", "refinement_admitted": False, "canonical": False,
            "physical_common_support": "BLOCKED"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("raw", "analysis", "candidates", "store", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    report = audit(args.raw, args.analysis, args.candidates, args.store)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
