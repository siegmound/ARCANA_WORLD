"""Store and verify RAW-FIRST histories for the scoped R31 observations."""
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


def ingest(work, store, label, version, grid, cells, resolution, clock, files, report, outcome, causal=(), support_kind="SNAPSHOT"):
    registry = ProviderRegistry()
    engine = ExperimentalProviderRun(registry, store, f"ARCANA_R31_{label}")
    raw_domain = f"{label}_native_evidence"
    spatial = SpatialSupport(grid, tuple(cells), resolution)
    time = TimeSupport(f"R31_{label}_RAW", clock, support_kind)
    raw_hash = artifact(files[0]).sha256
    registry.register(ProviderDescriptor(label, raw_domain, version,
        {"raw_identity": {"units": "SHA256", "semantic_role": "native file identity"}},
        grid, spatial.native_resolution, time.support_kind, "RAW-FIRST diagnostic evidence", "FIXTURE_ONLY",
        raw_hash, raw_hash, {"consumers": ("R31_native_audit",), "epochs": (time.time_key,)},
        adapter_id="r31_native_history"))
    specs = {"runtime": artifact(Path(sys.executable)), "dataset": artifact(files[0]),
             "contract": artifact(HERE/"contract.json"), "adapter": artifact(Path(__file__))}
    binding = engine._preflight(RunSpec(label, raw_domain, "R31_native_audit", time, time.time_key,
        0., 0., spatial, ("KNOWN",)*len(cells), (label+" experimental owner",)*len(cells), {"raw_identity": "SHA256"},
        specs, 10, 200000))
    hashes = {str(f.relative_to(work)): artifact(f).sha256 for f in files}
    causal_states = tuple(r["raw_state_id"] for r in causal)
    causal_prov = tuple(r["raw_provenance_id"] for r in causal)
    parent = ProvenanceRecord.create(activity="ARCANA_R31_NATIVE_RAW_CUSTODY",
        input_refs=(specs["contract"].sha256, *causal_states), source_refs=tuple(hashes.values()),
        parent_provenance_ids=causal_prov,
        attributes={"binding": binding, "provider_identity": version, "raw_sha256_by_relative_path": hashes})
    raw = DomainStateEnvelope.create(history_id=engine.history, branch_id=engine.branch, domain=raw_domain,
        time_support=time, spatial_support=spatial, support_class=SupportClass.FIXTURE_ONLY,
        authority_class=AuthorityClass.FIXTURE_ONLY, value={"raw_sha256_by_relative_path": hashes},
        parent_state_ids=causal_states, provenance_ids=(str(parent.record_id),), applicability={"canonical": False})
    store.append_transaction((parent, raw))
    derived_time = TimeSupport(f"R31_{label}_ADJUDICATED", clock, time.support_kind)
    review = ProvenanceRecord.create(activity="ARCANA_R31_NATIVE_INTERPRETATION",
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
    refs = {release: FAIR / (("" if release == "R30" else f"parent-{release}/") + "history.json")
            for release in ("R27", "R28", "R29", "R30")}
    prior = {release: read(path)["branches"] for release, path in refs.items()}
    assert [len(rows) for rows in prior.values()] == [6, 11, 9, 12]
    root = work / "history-store"
    shutil.copytree(FAIR / "history-store", root)
    store = HistoryStore(root)
    rows = {}
    geometry = work / "native_geometry_coupon"
    adaptive = work / "native_amr_bound_1"
    climate = read(work / "climate.json")
    aspect_ids = read(work / "adaptive.json")["corrected_report"]["owned_cell_ids"]
    rows["ASPECT_geometry"] = ingest(work, store, "ASPECT_geometry",
        "deal.II9.6.0:" + read(work / "build_geometry_coupon/identity.json")["binary_sha256"],
        "R29_SHELL_AMR", aspect_ids, "187 active cell owners; 180 interfaces at Q7",
        "Static geometry coupon",
        [geometry / name for name in ("cells.txt", "interfaces.txt", "boundary.txt", "RUN_EXIT.json")],
        work / "geometry.json",
        {"verdict": read(work / "geometry.json")["verdict"], "consumer": "Geology and terrain topology",
         "uncertainty": "Sampled Jacobians and fixed manufactured shell geometry."},
        (prior["R30"]["ASPECT_attribution"],))
    rows["ASPECT_corrected"] = ingest(work, store, "ASPECT_corrected",
        "ASPECT3.2.0-pre+R31:" + sha(adaptive / "CASE_SPEC.json"),
        "R29_SHELL_AMR", aspect_ids, "187 active cell owners; 180 AMR interfaces",
        "Manufactured t=0 s, final serial solution",
        [adaptive / "output" / name for name in ("G46_s0_r0_STATE.dat", "G46_s0_r0_B.dat", "R29_C_r0.dat")]
            + [adaptive / "CASE_SPEC.json", adaptive / "RUN_EXIT.json"], work / "adaptive.json",
        {"verdict": read(work / "adaptive.json")["verdict"], "consumer": "Geology pressure and mechanics",
         "uncertainty": "Affine RHS incompatibility and aggregate residual persist after pressure-mode recovery."},
        (rows["ASPECT_geometry"], prior["R29"]["ASPECT_AMR_1"]))
    climate_cells = [f"T21-L10-gp-{j:02d}-{i:02d}" for j in range(32) for i in range(64)]
    for family, witness in zip(("cool", "warm"), climate["conditional_witnesses"], strict=True):
        label = "Climate_" + family
        rows[label] = ingest(work, store, label, "SOURCE/R30+ExoPlaSim3.4.2:" + climate["native_reused_sources"]["plasim.x"],
            "R30_SOURCE_T21_STATIC", climate_cells, "2048 Gaussian cells and 10 native sigma layers",
            "SOURCE at 210 Ma before reference, static numerical witness",
            [work / "vertical_columns.npz", work / "climate.json"], work / "climate.json",
            {"verdict": climate["verdict"], "witness": witness["witness"], "consumer": "SOURCE climate initialization",
             "uncertainty": "Cap unassigned, endpoint native initialization unobserved, mixed ownership unsupported."},
            (prior["R30"]["Climate_mapping"],))
    mom = work / "native_mom6_geometry"
    mom_report = read(work / "mom6.json")
    rows["MOM6_initialization"] = ingest(work, store, "MOM6_initialization",
        "MOM6:" + mom_report["build"]["MOM6_binary_sha256"],
        "R31_MOM6_INIT_SUPPORT", ["prescribed-center-wet-target"],
        "3x3 target support; native wet ownership unobserved",
        "Initialization rejected before evolution",
        [mom / "STDOUT.txt", mom / "topog.nc", mom / "input.nml", mom / "RUN_EXIT.json"],
        work / "mom6.json",
        {"verdict": mom_report["verdict"], "consumer": "Ocean native solvent and solute mass",
         "uncertainty": "Chosen center support is an input target. No native state or mass observation."})
    rows["Atmosphere_cap_feasibility"] = ingest(work, store, "Atmosphere_cap_feasibility",
        "Conditional species stock and cap mass:" + sha(work / "properties.json"),
        "ATMOSPHERIC_CAP_WITNESSES", [row["witness"] for row in climate["conditional_witnesses"]],
        "Two whole-cap candidate supports", "Static thermodynamic inventory",
        [work / "vertical_columns.npz", work / "climate.json"], work / "properties.json",
        {"verdict": "PARTIAL_CONDITIONAL_MASS_FEASIBILITY", "consumer": "Atmospheric energy and climate",
         "uncertainty": "Component mass feasibility only; mixture and internal energy remain unknown."},
        (rows["Climate_cool"], rows["Climate_warm"], prior["R29"]["Atmosphere_residual"]))
    inherited = {}
    for release, path in refs.items():
        name = f"parent-{release}/history.json"
        destination = work / name
        destination.parent.mkdir(exist_ok=True)
        shutil.copyfile(path, destination)
        inherited[release] = {"identities": {k: v["branch_id"] for k, v in prior[release].items()},
                              "relative_index": name, "index_sha256": sha(path)}
    report = {"branches": rows, "inherited": inherited, "total_histories": 38 + len(rows),
              "refinement_anchors": 0, "WORLD_HISTORY_advances": 0, "canonical": False,
              "history_scope": "Fixture-only provider evidence and causal parent records. Parent raw artefacts remain in their exact archive scopes.",
              "production_authority": "NONE"}
    verify_history(work, report)
    write(work / "history.json", report)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    if len(sys.argv) > 2:
        verify_history(root, read(root / "history.json"))
    else:
        main(root)
