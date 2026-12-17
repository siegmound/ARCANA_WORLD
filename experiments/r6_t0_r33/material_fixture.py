"""Manufactured G4 replay, confined to a FIXTURE_ONLY HistoryStore."""
from pathlib import Path
from dataclasses import replace
import sys

import numpy as np

from material_step import Energy, PatchState, StepLimits, advance, measure
from arcana_worldsim.r6.checkpoint import CheckpointEnvelope
from arcana_worldsim.r6.identity import BranchId, HistoryId
from arcana_worldsim.r6.provenance import ProvenanceRecord
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.state import AuthorityClass, DomainStateEnvelope, SpatialSupport, SupportClass, TimeSupport
from arcana_worldsim.r6.store import HistoryStore
from arcana_worldsim.r6.temporal import EventRecord

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent / "r6_t0_r31"))
from identity import sha, write

CONFIG = {"resolution": "one manufactured spherical face", "integrator": "start-tangent great-circle increment",
          "boundary": "closed material patch", "clock": "fixture seconds"}
HISTORY = str(HistoryId.from_payload({"scenario": "R33_G4_fixture"}))
BRANCH = str(BranchId.from_payload({"scenario": "R33_G4_fixture_provenance_branch"}))
RATE = 0.025
RUNTIME = {"material_operator_sha256": sha(CODE / "material_step.py"), "numpy": np.__version__}
LIMITS = StepLimits(1., 1., 1., .5, 1., .5, 1.)


def state0():
    vertices = np.array([[1., 0, 0.25], [1., 0.5, 0.25], [1., 0.1, 0.65]])
    vertices /= np.linalg.norm(vertices, axis=1)[:, None]
    return PatchState.from_snapshot({
        "clock_s": 0.0, "vertices": vertices, "triangles": ((0, 1, 2),), "node_ids": ("A", "B", "C"),
        "element_ids": ("PARENT-1",), "reference_radius_m": 6371000., "surface_radius_m": (6371000.,),
        "material_ids": (("fixture_crust", "fixture_mantle"),),
        "mass_kg": ((7e20, 1.3e21),), "density_kg_m3": ((2800., 3300.),),
        "temperature_K": ((750., 1450.),), "heat_capacity_J_kg_K": ((1000., 1200.),),
        "cumulative_energy_J": (0.,)*7,
    })


def move(state, dt, *, energy=None, limits=LIMITS, temp=None):
    v = np.asarray(state.vertices)
    tangent = RATE*state.reference_radius_m*(np.array([0, 0, 1.]) - v*v[:, 2, None])
    if energy is None:
        energy = Energy(300.*dt, 100.*dt, 50.*dt, 350.*dt, 0., 0., 350.*dt)
    return advance(state, tangent, dt, limits, state.density_kg_m3,
                   state.temperature_K if temp is None else temp, energy,
                   speed_upper_m_s=np.full(len(v), RATE*state.reference_radius_m),
                   orientation_floor=1e-4, energy_abs_J=1e-6, energy_rel=1e-12, tangent_rel=1e-13)


def exact_vertices(start, time_s):
    v = np.asarray(start.vertices)
    z = np.tanh(np.arctanh(v[:, 2])+RATE*time_s)
    tangent = v[:, :2]/np.linalg.norm(v[:, :2], axis=1)[:, None]
    return np.column_stack((tangent*np.sqrt(1-z*z)[:, None], z))


def persist(store, state, report, previous=None):
    parent = () if previous is None else (str(previous[0].state_id),)
    prv = () if previous is None else previous[0].provenance_ids
    prov = ProvenanceRecord.create(activity="R33_manufactured_material_patch", input_refs=parent,
                                    source_refs=(RUNTIME["material_operator_sha256"],), parent_provenance_ids=prv,
                                    attributes={"authority": "FIXTURE_ONLY"})
    clock = TimeSupport(str(state.clock_s), "fixture_seconds", "SNAPSHOT")
    spatial = SpatialSupport("manufactured_sphere", state.element_ids, "one radial sector")
    scope = dict(history_id=HISTORY, branch_id=BRANCH, time_support=clock, spatial_support=spatial,
                 authority_class=AuthorityClass.FIXTURE_ONLY, support_class=SupportClass.FIXTURE_ONLY,
                 provenance_ids=(str(prov.record_id),), parent_state_ids=parent)
    snapshot = DomainStateEnvelope.create(domain="geology_fixture", value={
        "time_s": state.clock_s, "area_m2": report["area_m2"].tolist(), "volume_m3": report["volume_m3"].tolist(),
        "thickness_m": report["thickness_m"].tolist()}, **scope)
    restart = DomainStateEnvelope.create(domain="geology_fixture_restart",
        value=state.snapshot() | {"forcing_cursor_s": state.clock_s, "provider_memory": "no_hidden_fixture_state"}, **scope)
    event = EventRecord.create(history_id=HISTORY, branch_id=BRANCH, time_key=clock.time_key,
        before_state_ids=parent, after_state_ids=(str(snapshot.state_id),), provenance_refs=(str(prov.record_id),),
        validation_status="FIXTURE_ONLY", details={"transition": bool(parent)})
    checkpoint = CheckpointEnvelope.create(history_id=HISTORY, branch_id=BRANCH, time_key=clock.time_key,
        restart_state_ids=(str(restart.state_id),), retained_history_state_ids=(str(snapshot.state_id),),
        runtime_identity=RUNTIME, configuration=CONFIG, seed_lineage={},
        upstream_dependency_ids=parent, restart_compatibility={"fixture": True},
        parent_checkpoint_id=None if previous is None else str(previous[1].checkpoint_id))
    records = (prov, snapshot, restart, checkpoint) if previous is None else (prov, snapshot, restart, event, checkpoint)
    store.append_transaction(records)
    return snapshot, checkpoint


def original_connectivity_fixture():
    from physical_inputs import witnesses
    from arcana_worldsim.r6.shellset_mesh.coordinates import _unit_vectors

    _, deck, pre, elements, _ = witnesses()
    ids = sorted({n for row in elements for n in row["nodes"]})
    index = {n: i for i, n in enumerate(ids)}
    ll = np.array([[deck.nodes[n-1].latitude_deg, deck.nodes[n-1].longitude_deg] for n in ids])
    vertices = _unit_vectors(ll)
    init = state0()
    shape = (len(elements), 2)
    cols = ("crust_density_kg_m3", "mantle_density_kg_m3")
    rho = np.array([[np.mean([pre[i][name] for i in row["nodes"]]) for name in cols] for row in elements])
    masses = np.broadcast_to(np.array([1.e17, 1.5e17]), shape)
    notes = init.snapshot() | {
        "vertices": vertices, "triangles": [[index[n] for n in row["nodes"]] for row in elements],
        "node_ids": [str(i) for i in ids], "element_ids": [str(row["parent_id"]) for row in elements],
        "surface_radius_m": [init.reference_radius_m]*len(elements),
        "material_ids": [("manufactured_crust", "manufactured_mantle")]*len(elements),
        "mass_kg": masses, "density_kg_m3": rho, "temperature_K": [[750., 1450.]]*len(elements),
        "heat_capacity_J_kg_K": [[1000., 1200.]]*len(elements),
    }
    source_geometry_state = PatchState.from_snapshot(notes)
    at_start = measure(source_geometry_state)
    # Strictly manufactured motion and density perturbation. Source PRE
    # geometry is an unchanged test input; there is no physical load.
    speed = .5
    velocity = np.cross([0., 0., speed], vertices)
    after, outcome = advance(source_geometry_state, velocity, 2., StepLimits(10, 10, 10, 10, 10, 10, 10),
        rho*1.0001, source_geometry_state.temperature_K, Energy(0., 0., 0., 0., 0., 0., 0.),
        speed_upper_m_s=np.full(len(vertices), speed), orientation_floor=1e-8,
        energy_abs_J=1e-6, energy_rel=1e-12, tangent_rel=1e-13)
    assert source_geometry_state.mass_kg == after.mass_kg
    assert np.allclose(outcome["volume_m3"]*1.0001, at_start["volume_m3"], rtol=2e-15, atol=0)
    return {"node_count": len(vertices), "element_count": len(elements), "relative_mass_error":
            float(np.max(abs(outcome["volume_m3"]*rho*1.0001-masses)/masses)), "scope": "FIXTURE_ONLY"}


def replay(root):
    initial = state0()
    store = HistoryStore(root/"history")
    start = persist(store, initial, measure(initial))
    half, first_report = move(initial, .25)
    first = persist(store, half, first_report, start)
    restart_store = HistoryStore(root/"history")
    actual_checkpoint = next(x for x in restart_store.checkpoints() if x.checkpoint_id == first[1].checkpoint_id)
    assert actual_checkpoint.compatible_with(runtime_identity=RUNTIME,
                                             configuration_sha256=first[1].configuration_sha256,
                                             seed_lineage={}, required_dependencies=(str(start[0].state_id),),
                                             restart_compatibility={"fixture": True})
    state = next(s for s in restart_store.states() if str(s.state_id) in actual_checkpoint.restart_state_ids)
    payload = dict(state.value)
    assert payload.pop("forcing_cursor_s") == half.clock_s and payload.pop("provider_memory") == "no_hidden_fixture_state"
    restarted, restart_report = move(PatchState.from_snapshot(payload), .25)
    continuous, continuous_report = move(half, .25)
    assert restarted == continuous
    assert np.array_equal(restart_report["thickness_m"], continuous_report["thickness_m"])
    final = persist(restart_store, restarted, restart_report, first)
    event = next(e for e in restart_store.events() if e.time_key == "0.5")
    assert event.before_state_ids == (str(first[0].state_id),) and event.after_state_ids == (str(final[0].state_id),)
    query = HistoryQueryService(restart_store)
    assert query.state_at(history_id=HISTORY, branch_id=BRANCH, domain="geology_fixture", time_key="0.5").state.state_id == final[0].state_id
    expected = exact_vertices(initial, .5)
    full, _ = move(initial, .5)
    coarse_error = float(np.linalg.norm(np.asarray(full.vertices)-expected, axis=1).max())
    half_error = float(np.linalg.norm(np.asarray(restarted.vertices)-expected, axis=1).max())
    step_error = float(np.linalg.norm(np.asarray(restarted.vertices)-np.asarray(full.vertices), axis=1).max())
    assert 0.45 < half_error/coarse_error < .55
    assert step_error < 2e-5
    assert not np.array_equal(measure(initial)["area_m2"], restart_report["area_m2"])
    assert np.allclose(restart_report["volume_m3"], measure(initial)["volume_m3"], rtol=2e-15, atol=0)
    reject = {}
    for key, kwargs in {
        "negative_work": {"energy": Energy(0, 0, 10, 0, 0, 0, 0)},
        "unknown_bound": {"limits": replace(LIMITS, event_s=None)},
    }.items():
        try:
            move(initial, .25, **kwargs)
        except ValueError:
            reject[key] = "PASS"
        else:
            raise AssertionError(key)
    thermal_temp = ((750.125, 1450.0),)
    heat = 7e20*1000.*.125
    heated, heat_result = move(initial, .25, temp=thermal_temp, energy=Energy(0., 0., 0., 0., heat, 0., 0.))
    assert heated.temperature_K == thermal_temp and heat_result["thermal_change_J"] == heat
    return {"verdict": "PASS_MANUFACTURED_CONSERVATIVE_STEP_AND_RESTART", "mass_kg": restarted.mass_kg,
            "initial_area_m2": measure(initial)["area_m2"].tolist(), "final_area_m2": restart_report["area_m2"].tolist(),
            "volumes_m3": restart_report["volume_m3"].tolist(), "thickness_m": restart_report["thickness_m"].tolist(),
            "mass_error_kg": restart_report["mass_error_kg"],
            "relative_mass_error": float(np.max(abs(restart_report["volume_m3"]*np.array(restarted.density_kg_m3) -
                                                     np.array(restarted.mass_kg))/np.array(restarted.mass_kg))),
            "source_geometry_manufactured_variant": original_connectivity_fixture(), "energy_residual_J": restart_report["energy_residual_J"],
            "full_step_chord_error": coarse_error, "two_half_chord_error": half_error, "halving_ratio": half_error/coarse_error,
            "thermal_and_negative_checks": {"independent_fixture_heat_J": heat, **reject},
            "checkpoint": str(actual_checkpoint.checkpoint_id), "snapshot": str(first[0].state_id),
            "event": str(event.record_id), "continuation_byte_equal": True, "canonical": False, "physical_T1": None}


if __name__ == "__main__":
    root = Path(sys.argv[1])
    root.mkdir(exist_ok=False)
    write(root / "report.json", replay(root))
