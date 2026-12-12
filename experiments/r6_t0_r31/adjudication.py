"""Reconcile R31 evidence with the existing requirements and consumers."""
from pathlib import Path
import re
import sys

from identity import FAIR, read, sha, write

MOM_GROUP = {
    "CVMix-src": ["fce422195a0c58f15a55946b5ed517ba4365e232", "57a126667234f8fbea75446cda3d940a55fbaa4a86fabe21c8678d80006588ea"],
    "GSW-Fortran": ["29e64d652786e1d076a05128c920f394202bfe10", "092e4e7d80eb6459ca7c82a056c92d1331b779521cf5f6dc654e54cac82bbec5"],
}


def mom6(work):
    case = work / "native_mom6_geometry"
    build = read(work / "build_mom6/identity.json")
    loader = read(work / "mom6_loader/report.json")
    log = case / "STDOUT.txt"
    fatal = "There must be at least 1 valid entry in input_filename in MOM_input_nml in input.nml."
    assert fatal in log.read_text()
    assert "parameter_filename" not in (case / "input.nml").read_text()
    assert read(case / "RUN_EXIT.json")["exit_code"] == 1
    assert not (case / "ocean_geometry.nc").exists() and not (case / "r31_user_source.txt").exists()
    src = f"build_mom6/MOM6-{build['MOM6_commit']}"
    parser = work / src / "src/framework/MOM_get_input.F90"
    assert "if (len_trim(trim(parameter_filename(io))) > 0)" in parser.read_text()
    for name, (_, digest) in MOM_GROUP.items():
        assert sha(work / "mom6-package-source" / f"{name}.tar.gz") == digest
    return {
        "verdict": "BLOCKED_NATIVE_GEOMETRY_INITIALIZATION",
        "build": build, "pinned_upstream_packages": MOM_GROUP, "loader": loader,
        "geometry_smoke": {
            "invocations": 1, "exit": 1, "native_fatal": fatal,
            "source_sha256": sha(parser), "log_sha256": sha(log),
            "attribution": "The setup supplied input_filename, which identifies the initialization mode. The parameter reader iterates over parameter_filename, despite the wording of its fatal error.",
            "future_input_discriminator": "Check both the initialization selector and parameter_filename before any newly ratified launch.",
            "source_calls": 0, "native_state": None,
        },
        "topology_target": {"shape": [3, 3], "wet_area_m2": 25, "nominal_layer_depth_m": [5, 5, 5],
                            "dry_neighbors": 8, "closed_u_v_faces_required": True, "reentry": False},
        "source_implementation": "Independent liquid precipitation and salt_flux; positive requests convert with kg_m2s_to_RZ_T and are gated by mask2dT. Output post-conversion observations require an actual native forcing call.",
        "predeclared_60s_targets_kg": {"zero": [0, 0], "pure": [75, 0], "saline": [72.375, 2.625]},
        "conservation_arms": {"invocations": 0, "status": "BLOCKED", "phase_observations": None,
                              "numerical_acceptance_tolerance": None},
        "source_fallback": "Prior R30 FMS/NUOPC call paths retain distinct sign conventions and need their own binding before application.",
        "NEMO_Contract_A": read(FAIR / "mom6.json")["NEMO_A"],
        "independent_manufactured_ledger": read(FAIR / "mom6.json")["manufactured_ledger"],
        "individual_ions": "UNKNOWN",
    }


def properties(work):
    parent = read(FAIR / "properties.json")
    cap_witnesses = []
    for row in read(work / "climate.json")["conditional_witnesses"]:
        cap = row["cap"]["unresolved_mass_kg"]
        stocks = row["dry_species_kg"] | {"H2O": row["governed_water_vapor_kg"]}
        cap_witnesses.append({
            "witness": row["witness"], "cap_mass_kg": cap,
            "component_feasibility_kg": {
                species: [max(0., cap-sum(value for key, value in stocks.items() if key != species)), min(cap, mass)]
                for species, mass in stocks.items()
            },
            "coefficients": "Joint sum equals conditional cap mass. Bounds use whole stocks and positivity only.",
            "cap_composition": None, "internal_energy_J": None,
        })
    return {
        "parent_properties_sha256": sha(FAIR / "properties.json"),
        "energy": {
            "parent": parent["energy"], "new_conditional_cap_feasibility": cap_witnesses,
            "coupled_humid_residual": {"status": "UNKNOWN", "source": "https://iapws.org/relguide/SeaAir.pdf",
                                     "applicability": "Fixed-composition dry air with water. The candidate CO2 mixtures require an applicable mixed residual and common energy reference."},
            "condensate_and_ice": "UNKNOWN by physical ownership and phase support",
            "net_heat_work": "UNBOUNDED",
            "static_complete_energy": "PARTIAL", "executed_transfer_conservation": "BLOCKED",
        },
        "Deep": {
            "parent": parent["Deep"],
            "core_target": {"atomic_fractions": [0.8, 0.1, 0.1], "P_GPa": 150, "solidus_K": [3110, 60],
                            "verdict": "BLOCKED", "partition": None, "hot_pair_density": None,
                            "Gibbs_reference": None, "caloric_derivatives": None, "latent_heat": None,
                            "evidence": [
                                ["https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2026JB034060", "Phase evidence. No matched coexisting density/caloric join admitted."],
                                ["https://agupubs.onlinelibrary.wiley.com/doi/10.1002/2014GL060670", "Hugoniot of Fe-9 wt% Ni-10 wt% Si. Composition and thermodynamic path differ."],
                                ["https://agupubs.onlinelibrary.wiley.com/doi/10.1002/2017JB014723", "Alternate core-composition Hugoniot. No target isothermal coexistence join."],
                            ]},
            "dry_target": {"P_GPa": 40, "T_K": 1885, "phase_assemblage": None, "verdict": "BLOCKED"},
            "hydrous_target": {"P_GPa": 6, "T_K": 1948, "run_specific_modal_water_redox_caloric_join": None,
                               "source": "https://www.sciencedirect.com/science/article/pii/S0012821X25003723",
                               "verdict": "BLOCKED"},
        },
        "effective_core_active": False, "M01": 0,
    }


def roles(work):
    b = read(FAIR / "budgets.json")
    fixture = read(work / "common_support.json")
    assert fixture["status"] == "PASS_R22_MANUFACTURED_PREFLIGHT" and fixture["rejections"]
    return {
        "status": "BLOCKED_PHYSICAL_P3", "Orchestrator_First": True, "new_physical_benchmarks": 0,
        "R30_budget_report_sha256": sha(FAIR / "budgets.json"), "R30_budget_verdict": b["verdict"],
        "R22_common_support_sha256": sha(work / "common_support.json"),
        "endpoints": {
            "atmosphere": {"provider": "ExoPlaSim 3.4.2", "status": "PARTIAL",
                           "needs": ["independent accepted water storage", "applied evaporation and precipitation",
                                     "source and filter corrections", "moist internal, gravitational and kinetic energy",
                                     "mechanical work and dissipation"]},
            "ocean": {"provider": "NEMO A volume/tracer; MOM6 B physical mass candidate", "status": "BLOCKED",
                      "needs": ["independent solution and constituent mass", "applied loading", "energy and face posts",
                                "native accepted geometry and clock"]},
            "land_hydrology": {"status": "PARTIAL", "needs": ["dated owned water storage", "applied routing/runoff", "soil hydrology energy"]},
            "cryosphere": {"status": "BLOCKED", "needs": ["owned ice/snow mass, latent heat and phase transfers"]},
            "orchestrator": {"status": "PASS_R22_MANUFACTURED_PREFLIGHT",
                             "needs": ["matched support, clock, uncertainty and independent before/after state",
                                       "independent observed applied contributions at both endpoints"]},
        },
        "slab": "Exo climate boundary temperature; independent liquid mass belongs to a qualified ocean endpoint.",
        "expected_and_observed_independent": True,
    }


REQUIREMENT_EVIDENCE = (
    "Existing spherical Newtonian reference binds vertical diagnostic calculations.",
    "MOM6 build and loader pass. Geometry smoke stops at the parameter file selection; native constituent conservation remains unobserved.",
    "No matched phase assemblage at 40 GPa/1885 K or run-specific joined hydrous observables at 6 GPa/1948 K.",
    "Same-composition phase data remain local; 150 GPa hot coexisting densities, partition and caloric authority are unbound.",
    "Conforming shell fixes the pressure null modes. Affine RHS compatibility and full serial aggregate fail; physical absolute datum and CMB remain unbound.",
    "5772 K reference and two vertical witness joins are diagnostic only. Cap composition, moist residual, boundary energy and actual native ownership are open.",
    "R22 manufactured support and negatives replay. Geographic and native mass endpoints leave physical interface laws unadmitted.",
    "No new physical transfers or inventory allocations. Existing deduplication remains scoped to its admitted fixtures.",
)
CONSUMERS = {
    "Geology and terrain": "Common mapped subfaces qualify geometric support; rejected adaptive solve supplies no physical strain or load.",
    "Climate and hydrology": "Two profile/stellar witnesses and the binary coastal ownership bound identify the unresolved initialization joins.",
    "Parent material and soils": "R30 owned land elevation and R31 coastal preflight constrain where physically valid water and sediment posts can be assigned.",
    "Deep": "Core phase observations and pressure-limited thermal comparator remain separate; exact hot alloy and mantle property joins are open.",
    "Flora and fauna": "Governed support for habitat remains dependent on admissible soil, seasonal climate and geography.",
    "Freshwater and marine ecology": "Mixed coastal ownership and independent salt, solvent and heat posts remain unbound.",
    "Material and biological resources": "Independent geology, resource stocks and transfers remain queryable. Physical availability needs admitted property and inventory joins.",
    "Human populations and civilizations": "Inherited dated-query fixtures remain available; regional climate, ecology and resource dependencies remain open.",
}


def requirements(work):
    d = read(FAIR / "requirements.json")
    assert len(d["requirements"]) == len(REQUIREMENT_EVIDENCE) == 8
    for row, evidence in zip(d["requirements"].values(), REQUIREMENT_EVIDENCE, strict=True):
        row["R31_adjudication"] = evidence
    assert [k for k, v in d["requirements"].items() if v["status"] == "PASS"] == ["CANON_R_G_SCOPE"]
    d["R31_report_sha256"] = {name: sha(work/f"{name}.json") for name in
                              ("geometry", "adaptive", "mom6", "climate", "roles", "properties")}
    assert d["T0_R_D"] == "CLOSED_1_OF_8"
    return d


def consumers():
    d = read(FAIR / "consumers.json")
    for row in d["histories"]:
        row["R31_adjudication"] = CONSUMERS[row["domain"]]
    d["R31_history_scope"] = {
        "temporal_checkpoint": "Native Exo serializer and reproduced scoped continuations",
        "mesh_refinement": "Owned adaptive topology and conforming geometry coupon",
        "transfer_certificate": "R30 manufactured polynomial transfer at its declared support",
        "admitted_historical_anchor": "None", "RESOURCE_HISTORY": "First-class independent domain",
    }
    return d


def regression(work, label="regression"):
    job = work / label
    outcome = read(job / "RUN_EXIT.json")
    assert outcome["exit_code"] == 0 and not outcome["remaining"]
    assert re.search(r"\b156 passed\b", (job / "STDOUT.txt").read_text())
    return {"verdict": "PASS", "passed": 156, "source": "R30 scoped suite", "raw_stdout_sha256": sha(job / "STDOUT.txt")}


def resources(work):
    rows = {}
    for p in sorted(work.glob("*/RUN_EXIT.json")):
        d = read(p)
        spec = read(p.parent / "job.json")
        assert not d["remaining"] and not d["timeout"] and not d["resource_abort"]
        rows[p.parent.name] = {"exit": d["exit_code"], "wall_s": d["wall_s"],
                               "aggregate_pss_bytes": d["peak_aggregate_pss_observed_bytes"],
                               "case_limit_pss_bytes": spec["aggregate_pss_abort_bytes"], "timeout_s": spec["timeout_s"],
                               "affinity": spec["argv"][2], "remaining_process_count": len(d["remaining"])}
    assert max(r["aggregate_pss_bytes"] for r in rows.values()) < 500_000_000_000
    return {
        "supervised_jobs": rows, "strict_global_limits_bytes": {"RAM": 500_000_000_000, "final_disk": 500_000_000_000},
        "native_invocations": {"ASPECT_geometry": 1, "ASPECT_AMR_serial": 1, "ASPECT_AMR_MPI": 0,
                               "MOM6_loader": 1, "MOM6_geometry": 1, "MOM6_Contract_B": 0, "ExoPlaSim_geographic": 0},
        "setup_recoveries": {
            "geometry_coupon": "Native coupon output was valid; offline JSON serialization recovered.",
            "ASPECT_AMR": "Initial wrapper rejected missing mapped plugin filenames before model start. One model launch.",
            "MOM6": "Dependency CMake recovery, AUTOCONF source-root recovery and pinned gitlink packages assembled within one isolated native binary tree.",
        },
        "GPU_invocations": 0,
    }


if __name__ == "__main__":
    work = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else work
    for key, fn in (("mom6", mom6), ("properties", properties), ("roles", roles),
                    ("requirements", requirements), ("consumers", lambda _: consumers()),
                    ("regression", regression), ("resources", resources)):
        write(out / f"{key}.json", fn(work))
