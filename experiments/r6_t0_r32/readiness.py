"""Bind R31 custody and materialize the R32 launch and continuation gates."""
from pathlib import Path
import re
import sys

import numpy as np
from scipy.io import netcdf_file

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent / "r6_t0_r31"))
from identity import REPO, git, read, sha, write
sys.path.insert(0, str(CODE.parent / "r6_thermo_provider_pilot_v1"))
from arcana_g47_archive import verify as exact_inventory

R31 = REPO.parent / "ARCANA_R6_T0_R31_DELIVERY_NEW01"
PARENT = "R6_T0_P1R31_20261212_NEW01"
FAIR = R31 / "fair-fresh-restore" / PARENT
PUBLIC = R31 / "github-remote-restore" / PARENT


def baseline():
    receipt_file = CODE.parent / "r6_t0_r31/receipt.json"
    receipt = read(receipt_file)
    science = "3abdf98e5b8b0c5ef5ea444b4f70c7f2f7fea1eb"
    final = "0025c308898ff166c18d533ff0892fc4bfe3aec8"
    evidence = "220ceb2bdcc94e1312418943944a17ebae34a42c"
    assert git(REPO, "rev-parse", final+"^") == science == receipt["scientific_commit"]
    assert git(R31/"github-remote-fresh", "rev-parse", "HEAD") == evidence == receipt["GitHub_evidence_commit"]
    refs = {branch: sha_ for sha_, branch in (line.split() for line in (R31/"verified-final-remote-refs.txt").read_text().splitlines())}
    assert refs["refs/heads/r6/g36r2-fair-repair-20261127"] == final
    assert refs["refs/heads/evidence/r6-t0-p1r31-20261212-new01"] == evidence
    for scope, root, count in (("fair", FAIR, 637), ("github", PUBLIC, 19)):
        actual = exact_inventory(root)
        row = receipt["archives"][scope]
        assert actual["files"] == row["files"] == count and actual["manifest_sha256"] == row["manifest_sha256"]
        assert sha(R31/f"r31-{scope}.tar.zst") == row["archive_sha256"]
    assert receipt["local_custody_and_replay"]["scientific_reports_recomputed"] == 11
    assert receipt["scoped_regressions"]["after_FAIR_restore"] == 156
    assert receipt["history"]["inherited"] + receipt["history"]["R31"] == 44
    local_sources = (
        "PROJECT_LEDGER/DECISIONS.md", "PROJECT_LEDGER/STATUS.md", "PROJECT_LEDGER/NEXT_ACTION.md", "PROJECT_LEDGER/ROADMAP.md",
        "docs/strategy/R6_WORLD_HISTORY_OBJECTIVE_CHARTER.md", "docs/strategy/R6_WORLD_HISTORY_ARCHITECTURE_FREEZE.md",
        "docs/arcana/R6_FIRST_PHYSICAL_GEODYNAMICS_T0_T1_EXPLORE_FAIR_20261103.md",
        "experiments/first_physical_geodynamics_v1/README.md", "experiments/first_physical_geodynamics_v1/audit.py",
        "R6_FIRST_INTERVAL_NUMERICAL_STEPPING_CONTRACT.md", "docs/arcana/B6D_AUTHORIAL_MVP_FIRST_STEP_MODEL_FREEZE.md",
        "docs/arcana/B6E_MINIMAL_MVP_FIRST_STEP_MODEL_IMPLEMENTATION.md", "experiments/r6_t0_r12/independent_subsystems.json",
        "experiments/r6_t0_r6/t0_r_d_gate.json", "experiments/r6_t0_r31/receipt.json", "experiments/r6_t0_r31/contract.json",
        "experiments/r6_t0_r31/admission.md", "experiments/r6_t0_r31/RESTORE.md",
    )
    from hashlib import sha256
    import subprocess
    # Match the exact input versions even after the R32 ledger is committed.
    inputs = {path: sha256(subprocess.check_output(["git", "-C", str(REPO), "show", f"{final}:{path}"])).hexdigest()
              for path in local_sources}
    return {"R31_scientific": science, "R31_final": final, "R31_evidence": evidence,
            "receipt_sha256": sha(receipt_file), "archives": receipt["archives"], "read_sources": inputs,
            "inherited_reports": 11, "inherited_regressions": 156, "inherited_histories": 44}


def mom6(work):
    old = work / "native_mom6_geometry_r32"
    case = work / "native_mom6_geometry_r32_5x5"
    assert "MOM_input has been opened successfully" in (old / "STDOUT.txt").read_text()
    assert "whalo is greather global domain size" in (old / "STDOUT.txt").read_text()
    output = case / "ocean_geometry.nc"
    vertical = case / "Vertical_coordinate.nc"
    with netcdf_file(output, "r", mmap=False) as ds:
        fields = {name: ds.variables[name][:] for name in ("Ah", "D", "wet", "dxCvo", "dyCuo")}
    wet = fields["wet"].astype(bool)
    assert wet.shape == (5, 5) and wet[2, 2] and np.count_nonzero(wet) == 1
    assert np.array_equal(fields["wet"], wet)
    assert fields["Ah"][wet].item() == 25.0 and fields["D"][wet].item() == 15.0
    assert not np.count_nonzero(fields["dxCvo"]) and not np.count_nonzero(fields["dyCuo"])
    with netcdf_file(vertical, "r", mmap=False) as ds:
        assert ds.dimensions["Layer"] == 3 and ds.dimensions["Interface"] == 4
    stdout = (case / "STDOUT.txt").read_text()
    assert "whalo =    4, ehalo =    4, shalo =    4, nhalo =    4" in stdout
    assert "Unable to find variable HBBL" in stdout
    assert not list(case.glob("R32_IC*.nc"))
    assert not (case / "r31_user_source.txt").exists()
    assert all(read(r / "RUN_EXIT.json")["exit_code"] == 1 for r in (old, case))
    return {
        "status": "PASS_HORIZONTAL_CLOSED_GEOMETRY__BLOCKED_FULL_INITIAL_STATE_AND_CONTRACT_B",
        "R31_MOM6_sha256": sha(FAIR / "mom6.json"),
        "3x3": {"result": "FAIL_FMS_GLOBAL_HALO_CHECK", "log_sha256": sha(old / "STDOUT.txt")},
        "5x5": {"result": "PASS_HORIZONTAL_GEOMETRY_BEFORE_HBBL_STOP", "geometry_sha256": sha(output),
                "vertical_coordinate_sha256": sha(vertical), "log_sha256": sha(case / "STDOUT.txt"),
                "wet_center": [2, 2], "wet_area_m2": 25, "wet_depth_m": 15, "dry_neighbors": 24,
                "halo": [4, 4], "open_faces": 0, "native_layer_count": 3,
                "actual_layer_thickness_m": None, "native_state": None},
        "remaining": ["bind HBBL and applicable bottom-stress parameters against all active readers",
                      "obtain full initial conditions, layer thickness and configuration clock",
                      "observe independently applied solvent and dissolved mass with native state and phase records"],
        "Contract_B": {"executions": 0, "status": "BLOCKED_FULL_INITIAL_STATE_AND_NATIVE_APPLIED_SOURCE",
                       "posts_kg": {"zero": [0, 0], "pure": [75, 0], "saline": [72.375, 2.625]}},
    }


def launch(work):
    reg = read(work / "regional.json")
    assert reg["first_physical_T1"] is None
    initial = reg["sealed_history"]
    return {
        "status": "BLOCKED_BEFORE_PHYSICAL_RATIFICATION",
        "baseline_target": "210 Ma regional plate-5 cut in ShellSet/SHELLS. Original C028/C029 contact retained as the second candidate.",
        "frozen_support": {"nodes": [row["parent_id"] for row in reg["plate_5_patch"]["nodes"]],
                           "elements": [row["parent_id"] for row in reg["plate_5_patch"]["elements"]],
                           "numerical_input_manifest": initial["SHELLSET_REGIONAL_MANIFEST"],
                           "physical_T0_identity": None},
        "execution_gate": "G1 applicable domain + G2 local constitutive applicability + consistent G3 load/forcing + implemented/observed G4 + exact contract ratification",
        "native_provider": "ShellSet/SHELLS with existing S1B PRE reader and solver",
        "physical_runtime_input_hashes": None,
        "clock": {"T0_age_Ma": 210, "proposed_ceiling_years": 10, "selected_dt_years": None,
                  "limit_rule": "Take earliest positive bound from temporal forcing expiry, derived advection/stencil CFL where used, element orientation/quality, positive stock or thickness, thermomechanical stability if active, contact and event localization, and approved maximum.",
                  "unbound_local_terms": ["differential velocity and strain bounds", "constitutive or thermal stability", "forcing validity end", "local event/contact and orientation tolerances"],
                  "conditional_rift_years": 27123.405156, "rift_is_an_inherited_conditional_upper_bound_for_its_process": True},
        "acceptance": {
            "numerical_tolerances": None,
            "freeze_before_run": ["native nonlinear and linear residuals", "force torque and virtual work with independent normalization",
                                  "local mass/material closure and energy if active", "step convergence, provenance and restart equivalence"],
            "required_actual_outputs": ["velocity, strain and stress with support", "boundary reactions and work",
                                        "positive oriented updated geometry", "density, thickness and material stocks",
                                        "temperature and actual exchanges on active support", "uncertainty and validity"],
            "stop": ["unknown required input", "nonconvergence", "geometry/stock failure", "unlocalized contact or event",
                     "boundary validity expiry", "conservation or provenance failure", "budget abort"],
        },
        "resource_proposal": {"ordinary_warning_simultaneous_bytes": 100_000_000_000,
                              "globally_strict_bytes": 500_000_000_000, "per_case_budget": None},
        "existing_R6_interfaces": {
            "raw_and_scope": "ExperimentalProviderRun + DomainStateEnvelope + SpatialSupport + TimeSupport",
            "forcing": "ForcingRecord with valid physical interval and source identity",
            "transaction": "HistoryStore.append_transaction over provenance, scoped state and actual EventRecord, with a distinct CheckpointEnvelope",
            "query": "HistoryQueryService exact state difference, provenance and restart verification",
        },
        "continuation": {
            "status": "BLOCKED_NO_ACCEPTED_T1",
            "protocol": ["Recover native state and updated geometry/stock, solver memory, forcing/event cursor and ledger from immutable checkpoint.",
                         "Query the separate historical snapshot by support, resolution and timestamp. Verify raw→T1 lineage.",
                         "Validate restart by executing the next eligible step and compare against a continuous reference under frozen tolerances.",
                         "Recompute all timestep bounds from T1; hold inactive domains at their last-valid clock and query unsupported times as UNKNOWN."],
            "restart_checkpoint": None, "historical_snapshot": None, "next_dt": None,
        },
    }


GLOBAL_GAPS = {
    "CANON_R_G_SCOPE": "Existing spherical Newtonian reference remains admitted.",
    "CONSERVATIVE_COMPLETE_ELEMENT_ISOTOPE_VOLATILE_STOCK": "Native ocean horizontal geometry adds no native applied constituent mass or global inventory closure.",
    "ALL_PATH_MANTLE_LOCAL_PHASE_AND_MELT": "PRE regional thermophysical roles neither assign regional creep nor provide the all-path global phase/melt closure.",
    "ALL_PATH_HOT_CORE_COMPOSITION_EOS": "Preserve independently bounded subsolidus and solidus evidence; hot coexistence, caloric anchor and partition remain open.",
    "ABSOLUTE_PRESSURE_AND_CMB_GEOMETRY_AUTHORITY": "ASPECT attribution diagnoses synthetic boundary flux without admitting physical pressure or CMB geometry.",
    "THERMAL_PROFILE_AND_BOUNDARY_SOURCE_AUTHORITY": "Finer static coastal ownership reduces binary error while native vertical/import, cap, humid residual and bounds remain open.",
    "INTERFACE_LAWS_OR_JUSTIFIED_BOUNDED_CLOSURE": "The original 5:11 pair has an exact owned edge and Euler opening, with no law or work/stock exchanges. R22 fixture scope retained.",
    "PRE_D12_NO_DOUBLE_COUNT": "The authenticated PRE roles remain usable on the regional support. Whole-planet PRE/D12 ownership and no-double-count closure remain conditional.",
}


def graph(work):
    requirements = read(FAIR / "requirements.json")
    assert requirements["requirements"].keys() == GLOBAL_GAPS.keys()
    for key, row in requirements["requirements"].items():
        row["R32_adjudication"] = GLOBAL_GAPS[key]
    assert [name for name, row in requirements["requirements"].items() if row["status"] == "PASS"] == ["CANON_R_G_SCOPE"]
    node = {
        "regional_source": {"status": "PASS_PLATE5_SOURCE_PATCH", "requires": []},
        "regional_constitutive": {"status": "BLOCKED_ROLE_ASSIGNMENT", "requires": ["regional_source"]},
        "regional_loads": {"status": "BLOCKED_CUT_BASAL_THERMO_WORK", "requires": ["regional_source", "regional_constitutive"]},
        "regional_physical_balance": {"status": "BLOCKED", "requires": ["regional_constitutive", "regional_loads"]},
        "regional_transient": {"status": "BLOCKED", "requires": ["regional_physical_balance"]},
        "regional_exact_authority": {"status": "PENDING_ELIGIBLE_CONTRACT", "requires": ["regional_transient"]},
        "regional_T1": {"status": "BLOCKED", "requires": ["regional_exact_authority"]},
        "regional_restart_continuation": {"status": "BLOCKED", "requires": ["regional_T1"]},
        "differentiated_B": {"status": "RATIFIED_FAMILY", "requires": []},
        "global_initialization_authority": {"status": "PENDING_EXACT_GLOBAL_STATE", "requires": ["differentiated_B", *GLOBAL_GAPS]},
        "global_T0": {"status": "BLOCKED", "requires": ["global_initialization_authority", "global_hydrostatic_and_EOS_checks"]},
        "global_hydrostatic_and_EOS_checks": {"status": "BLOCKED", "requires": ["differentiated_B", *GLOBAL_GAPS]},
        "global_active_providers": {"status": "BLOCKED", "requires": ["global_T0"]},
        "global_exchange_and_events": {"status": "BLOCKED", "requires": ["global_T0", "global_active_providers"]},
        "global_restart_and_governance": {"status": "BLOCKED", "requires": ["global_T0", "global_exchange_and_events"]},
        "canonical_forward": {"status": "BLOCKED", "requires": ["global_restart_and_governance"]},
    }
    node.update({name: {"status": row["status"], "requires": []} for name, row in requirements["requirements"].items()})
    return {
        "strategy": ["D-024", "P3_MINIMUM_CLOSED_SUBSYSTEM_CAUSAL_STORE", "A_FULL_MANTLE_ADAPTIVE", "differentiated B"],
        "targets": {"regional_EXPLORE": "regional_T1", "global_initialization": "global_T0", "canonical_forward": "canonical_forward"},
        "nodes": node, "original_global_requirement_report": requirements,
        "kinematic_MVP": "Conditional Euler and plate-local transport is represented independently, with topology/event validity and no complete shared-boundary transition. Rigid transport alone supplies no mechanical T1.",
        "active_regional_consumers": ["SOURCE", "Euler", "PRE/OrbData", "one eligible regional mechanical provider", "Existing R6 history interfaces"],
        "triggered_only_by_actual_dependencies": ["ASPECT if continuum required by chosen local process", "MOM6 for physical ocean mass",
                                                 "ExoPlaSim for climate forcing if consumed", "Deep for its independently authorized exchanges",
                                                 "ecology and resource consumers when their actual data dependencies exist"],
        "regional_cases": ["Preferred no-fault plate-5 selection from the recovered reference, pending G2/G3/G4",
                           "5:11 C028/C029 exact contact support, pending explicit physical accommodation"],
        "R31_requirements_sha256": sha(FAIR / "requirements.json"),
        "T0_R_D": "CLOSED_1_OF_8", "CANON_R_G_SCOPE": "PASS", "M01": 0, "WORLD_HISTORY_advances": 0,
    }


def check_history():
    from history_r31 import verify_history
    report = read(FAIR / "history.json")
    verify_history(FAIR, report)
    assert report["total_histories"] == 44
    return {"R27_to_R31_queries_and_lineage": "PASS", "histories": 44, "new_regional_T1": None,
            "source_SHA256": sha(FAIR/"history.json"), "new_canonical_history_events": 0}


if __name__ == "__main__":
    action, path = sys.argv[1:]
    work = Path(path)
    if action in ("baseline", "history"):
        write(work / f"{action}.json", (baseline if action == "baseline" else check_history)())
    else:
        for report, fn in (("launch", launch), ("dependencies", graph), ("mom6", mom6)):
            write(work / f"{report}.json", fn(work))
