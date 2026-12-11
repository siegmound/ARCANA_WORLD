"""Validate shared support against the retained R22 ledger without a provider launch."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

from arcana_worldsim.r6.identity import content_hash, thaw_json
from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.provider_run import Artifact, ExperimentalProviderRun, ParentRequirement, RunSpec
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.registry import ProviderDescriptor, ProviderRegistry, TemporalAuthorityRegistry
from arcana_worldsim.r6.state import AuthorityClass, DomainStateEnvelope, SupportClass, TimeSupport
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.temporal import EventRecord

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CONTRACT = REPO / "experiments/r6_t0_r22/exchange_contract.json"
SIDES = ("atmosphere", "ocean")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def preflight(engine, spec, contract, ledgers, posting_history, expected_ids, expected_support, expected_time):
    binding = engine._preflight(spec)  # Existing exact parent/provider contract without calling execute.
    if spec.spatial != expected_support or contract["interface_id"] not in spec.spatial.cell_ids:
        raise ValueError("COMMON_SUPPORT")
    if spec.time != expected_time or (contract["begin_s"], contract["end_s"]) != (0, 60):
        raise ValueError("COMMON_CLOCK_PHASE")
    if (contract["face_mask"] != "KNOWN_WET" or contract["orientation"] != "Atmosphere into ocean"
            or contract["area_m2"] <= 0):
        raise ValueError("COMMON_ORIENTED_WET_FACE")
    if spec.parent_state_ids != expected_ids:
        raise ValueError("ENDPOINT_STATE_IDENTITY")
    transfer = content_hash(contract)
    if transfer in posting_history or len({row["side"] for row in ledgers}) != len(ledgers):
        raise ValueError("DUPLICATE_TRANSFER")
    if tuple(row["side"] for row in ledgers) != SIDES or any(row["transfer_id"] != transfer for row in ledgers):
        raise ValueError("UNMATCHED_TRANSFER_PAIR")
    for row, stateref in zip(ledgers, expected_ids, strict=True):
        state = engine.store.read_state(stateref)
        if thaw_json(state.value["variables"]) != row["values"]:
            raise ValueError("UNBOUND_ENDPOINT_LEDGER")
    balances = {unit: sum(row["values"][unit][0] for row in ledgers) for unit in spec.units}
    if any(balances.values()):
        raise ValueError("NONCONSERVATIVE_INTERFACE")
    return {"transfer": transfer, "signed_sums": balances,
            "parents": binding["parents"], "status": "PASS_R22_MANUFACTURED_PREFLIGHT",
            "future_physical_admission": "BLOCKED_NO_COMMON_SUPPORT_ENDPOINT_CERTIFICATES",
            "unrepresented": ["salt", "interface mechanical work", "independent physical storage and forcing"]}


def audit(source, work):
    report = json.loads((source / "report.json").read_text())
    contract = json.loads(CONTRACT.read_text())
    store = HistoryStore(shutil.copytree(source / "history", work / "history"))
    registry = ProviderRegistry()
    engine = ExperimentalProviderRun(registry, store, "ARCANA_R22_MANUFACTURED_EXCHANGE")
    ids = tuple(report["states"][side]["state_id"] for side in SIDES)
    states = [store.read_state(identity) for identity in ids]
    space, time = states[0].spatial_support, states[0].time_support
    rows = [report["ledgers"][side] for side in SIDES]
    provenance_entries = [store.read_provenance(state.provenance_ids[0]) for state in states]
    units = provenance_entries[0]["attributes"]["binding"]["units"]
    for entry, side in zip(provenance_entries, SIDES, strict=True):
        path = source / side / "result.json"
        if entry["attributes"]["raw_sha256"] != sha(path) or json.loads(path.read_text()) != report["ledgers"][side]:
            raise ValueError("Raw exchange authority changed")
    requirements = tuple(ParentRequirement("R22 manufactured", state.domain, "signed integrated flux",
                       units, space, ("KNOWN",), (side,))
                         for state, side in zip(states, SIDES, strict=True))
    artifact = Artifact(CONTRACT, sha(CONTRACT))
    registry.register(ProviderDescriptor("R24 benchmark proposal", "shared_interface_preflight", "1",
                      {k: {"units": v, "semantic_role": k} for k, v in units.items()},
                      space.grid_id, space.native_resolution, "INTERVAL", "shared signed conservative ledger",
                      "FIXTURE_ONLY", artifact.sha256, report["transfer"],
                      {"consumers": ("benchmark_preflight",), "epochs": (time.time_key,)}, adapter_id="r24_exchange_preflight"))
    paths = {"runtime": Path(sys.executable), "dataset": CONTRACT, "contract": CONTRACT, "adapter": Path(__file__).resolve()}
    spec = RunSpec("R24 benchmark proposal", "shared_interface_preflight", "benchmark_preflight",
                   time, time.time_key, 0., 0., space, ("KNOWN",), ("shared interface",), units,
                   {key: Artifact(path, sha(path)) for key, path in paths.items()}, 20, 8000, ids, requirements)
    valid = (spec, contract, rows, set(), ids, space, time)
    result = preflight(engine, *valid)
    negative = {
        "mismatched_support": (replace(spec, spatial=replace(space, cell_ids=("other_face",))), contract, rows, set()),
        "mismatched_clock": (replace(spec, time=TimeSupport("other_phase", "synthetic seconds", "INTERVAL")), contract, rows, set()),
        "mismatched_authority": (replace(spec, parent_requirements=(replace(requirements[0], authority=AuthorityClass.DIRECT_AUTHORITY), requirements[1])), contract, rows, set()),
        "duplicate_transfer": (spec, contract, rows, {report["transfer"]}),
        "duplicate_posting": (spec, contract, [rows[0], rows[0]], set()),
        "incompatible_state_ids": (replace(spec, parent_state_ids=ids[::-1], parent_requirements=requirements[::-1]), contract, rows, set()),
    }
    rejected = {}
    for name, args in negative.items():
        try:
            preflight(engine, *args, ids, space, time)
        except ValueError as exc:
            rejected[name] = str(exc)
        else:
            raise ValueError(f"Preflight admitted {name}")

    checkpoint = store.read_checkpoint(report["checkpoint"])
    event = EventRecord.from_dict(store.read_event(report["invalidation_event"]))
    assert set(checkpoint["restart_state_ids"]) == set(ids)
    temporal = TemporalAuthorityRegistry()
    temporal.register(event)
    provenance = ProvenanceRecord.create(activity="R24_READ_ONLY_LEDGER_ANALYSIS", input_refs=ids,
                 source_refs=tuple(row["attributes"]["raw_sha256"] for row in provenance_entries),
                 parent_provenance_ids=tuple(state.provenance_ids[0] for state in states),
                 attributes={"fixture_only": True, "invalid_after_s": event.details["previous_transfer_invalid_after_s"]})
    analysis_time = TimeSupport("R22_FACE_END_60", "synthetic seconds", "SNAPSHOT")
    derived = DomainStateEnvelope.create(history_id=engine.history, branch_id=engine.branch,
                  domain="fixture_exchange_balance", time_support=analysis_time, spatial_support=space,
                  support_class=SupportClass.FIXTURE_ONLY, authority_class=AuthorityClass.FIXTURE_ONLY,
                  value=result["signed_sums"], parent_state_ids=ids, provenance_ids=(str(provenance.record_id),),
                  event_refs=(event.record_id,), model_derived=True,
                  applicability={"canonical": False, "invalidated_for_reuse_after_s": 60})
    store.append_transaction((provenance, derived))
    query = HistoryQueryService(store)
    result.update(rejections=rejected, checkpoint=report["checkpoint"], invalidation_event=temporal.records()[0].record_id,
        raw_state_ids=list(ids), raw_payload_sha256=list(provenance.source_refs),
        derived_state_id=str(derived.state_id), derived_time=analysis_time.to_dict(), raw_time=time.to_dict(),
        lineage_ids=[row["state_id"] for row in query.lineage(str(derived.state_id))["state_lineage"]],
        resolutions=query.available_resolution(history_id=engine.history, region_cell_ids=space.cell_ids),
        fixture_refinement_candidates=len(query.refinement_candidates(history_id=engine.history, branch_id=engine.branch)))
    assert set(result["lineage_ids"]) == {*ids, str(derived.state_id)}
    return result


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as work:
        result = audit(Path(sys.argv[1]), Path(work))
    with Path(sys.argv[2]).open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
