"""Reconcile climate and solver evidence without invoking a production engine."""
import hashlib
import json
from pathlib import Path
import re
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE.parent / name) for name in ("r6_t0_r12", "r6_t0_r14")]
from gravity import sealed
from hierarchy import matrix

R16 = "649fb382d8d37f60a156091a1da2b5a055241e2c6a5fd0881c1c7ae7c68fe235"
R15 = "010f688011bc29c6e38e2d1dcc7668dc39aecf02b98c9df9ba8daa127c275086"


def load(path):
    return json.loads(path.read_text())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def climate(roots):
    frozen_path = REPO / "R6_BIOME4_PRODUCTION_INPUT_CONTRACT.json"
    frozen = load(frozen_path)
    acquisition = load(REPO / "R5_17_B7_A3F2_P7S_CANONICAL_CLIMATE_ACQUISITION_MANIFEST.json")
    files = []
    for item in acquisition["files"]:
        relative = item["local_relative_path"]
        copies = [path for root in roots for path in (root / relative,) if path.is_file()]
        files.append(dict(provider=item["provider"], relative=relative, expected_sha256=item["sha256"],
                          discovered=[{"path": str(path), "sha256": sha(path)} for path in copies],
                          upstream=item["canonical_metadata_source"]))
    runtime = frozen["runtime"]
    binary_paths = [root / runtime["executable_path"] for root in (REPO, *roots)]
    found = [dict(path=str(path), sha256=sha(path)) for path in binary_paths if path.is_file()]
    headers = ("monthly_temperature", "monthly_precipitation", "sunshine_or_cloud", "co2", "elevation", "soil")
    rows = []
    for anchor in frozen["anchor_coverage_matrix"]:
        cells = {key: anchor[key] for key in headers}
        cells.update(tmin="DIRECT_AUTHORITY_UNAVAILABLE. Frozen BIOME4 coldest-month derived option needs authorized monthly input.",
                     minimum_summer_temperature="UNKNOWN as separate quantity",
                     whc_six_layers=anchor["soil"], ksat_six_layers=anchor["soil"],
                     grid_and_mask="FULL_GRID_EXACT_JOIN_UNVERIFIED")
        rows.append(dict(age_ka=anchor["age_ka"], providers=cells, eligible=False, blockers=anchor["blocking_reason"]))
    return dict(BIOME4="INPUT_UNKNOWN_PRODUCTION_CLOSED", contract_sha256=sha(frozen_path), runtime=runtime,
                local_binary_matches=found, prior_cache_root=acquisition["external_root"], cache_entries=files,
                local_io_runtime={"numpy":np.__version__,"netcdf_inspection":"ncdump or netCDF4 on rehydrated exact cache"},
                native_temporal_analog="Krapp and Beyer historical terrestrial replay, P7C measured terrestrial external analogue",
                T0_SOURCE="Canonical SOURCE support only. No full-grid, all-checkpoint elevation or matching climate/soil mask authority.",
                candidate_prior="Earth-like analogues need independent applicability; no future ARCANA climate forcing admitted.",
                tested_route="P7C frozen CSV restored to its original digest and one 120 ka scalar replayed through ExperimentalProviderRun",
                evaluated_existing={
                    "pastclim": "Existing access to standard historical Krapp and Beyer monthly series. Exact release/grid/hash join needed before any use.",
                    "CHELSA-TraCE21k": "Bounded Earth historical comparator over late glacial anchors only; no 125/200 ka or future ARCANA.",
                    "SoilGrids_HWSD_HiHydroSoil": "Existing P7S route with present-endpoint SoilGrids and HWSD cross-check. HiHydroSoil derived. Historical soil needs pedogenesis and independent WHC/Ksat validation on frozen vertical layers.",
                    "P7S_pedotransfer": "Reuse measured texture, soil depth and water-retention/Ksat semantics only on the 65-cell endpoint cohort until extension passes."},
                vertical_layers_cm=[5,10,15,30,40,100], anchors=rows, production_runs=0)


def solver(out, r13, r15, r16):
    pin = load(HERE / "solver_contract.json")
    report = load(out / "solver/boomer.json")
    job = load(out / "solver/RUN_EXIT.json")
    stdout = (out / "solver/STDOUT.txt").read_text()
    actual = re.findall(r"^mode (\d+) L2 (\S+) energy_squared (\S+)$", stdout, re.M)
    A = matrix(sealed(r15, "gamg_three/bounded_exact.probe.A2", R15))
    V = np.loadtxt(sealed(r15, "gamg/buildsrc/modes.txt", R15))
    named = ["Tx", "Ty", "Tz", "Rx", "Ry", "Rz"]
    modes = []
    for row, name, vec in zip(actual, named, V.T, strict=True):
        _, error_l2, error_energy2 = row
        modes.append(dict(mode=name, relative_L2=float(error_l2)/float(np.linalg.norm(vec)),
                          relative_A_energy=float(np.sqrt(float(error_energy2)/(vec @ (A @ vec))))))
    warranted = (report["symmetry"] <= pin["symmetry_max"] and report["linearity"] <= pin["linearity_max"]
                  and report["positivity_min_sample"] > 0 and job["exit_code"] == 0 and not job["remaining"]
                  and "HYPRE_BoomerAMGSetInterpVecVariant() 2" in stdout
                  and "HYPRE_BOOMERAMGSetNodal() 1" in stdout)
    if not warranted or report["iterations"] or job["peak_aggregate_pss_observed_bytes"] > pin["aggregate_pss_bytes"]:
        raise ValueError("BOOMER_PROBE_SCOPE")
    old = load(sealed(r16, "coarse.json", R16))
    references = json.loads((r13 / "MANIFEST.json").read_text())["files"]
    reference_ids = {name: digest for name, digest in references.items()
                     if any(f"/{method}." in name for method in ("exact", "pressure", "rational"))
                     and name.endswith(".json")}
    return dict(verdict="PASS_SAMPLED_ACTION_ONLY", metrics=report, supervised={
                    key:job[key] for key in ("wall_s","sample_count","peak_aggregate_pss_observed_bytes","remaining")},
                mode_inverse_action=modes, archived_R16_coarse_projector=old["three_mode_interpolation"]["coarse"],
                mode_metric_note="BA v residual energy for full approximate nodal inverse, distinct from archived transfer projection.",
                MINRES_solve=False, reason="Independent positive-definiteness proof for the effective V-cycle including coarse action is absent.",
                alternate_backends={"Trilinos_ML":"installed in FAIR image, vector-null-space workflow requires distinct binding and action proof",
                                    "deal.II":"existing PETSc wrappers, no reason to replace the frozen operator bridge",
                                    "PETSc_GAMG":"R16 three/six mode limits retained"},
                references=reference_ids)


def audit(out, r13, r15, r16, climate_roots):
    cert = sealed(r16, "certificate.json", R16)
    g49 = dict(equivalence="PASS_EVIDENCE_ONLY", activation="INACTIVE_NO_SUBSEQUENT_AUTHORIAL_RATIFICATION",
               searched=["R17 handoff", "current turn", "maintained FAIR PROJECT_LEDGER and docs/arcana through baseline"],
               proposal_sha256=sha(HERE.parent / "r6_t0_r14/g49_equivalence_proposed.json"), certificate_sha256=sha(cert),
               S5=dict(verdict="FAIL", threshold=1e-10), scalable_backend="UNQUALIFIED", ASPECT_native="CLOSED",
               restart="CLOSED", physical_admission="CLOSED", new_S5_or_quadrature_runs=0)
    old_thermo = load(sealed(r16, "thermo.json", R16))
    thermo = dict(Song=dict(verdict="BLOCKED_CHARGE_REDOX_AND_EXACT_OBSERVATIONS",
        source="https://doi.org/10.1016/j.epsl.2025.119574",
        metadata="Primary article confirms KLB-1, 3–9 GPa and strong effect at 0.1 wt.% H2O. Exact endpoint charges and run tables not retrieved from accessible record.",
        preflight={"scope_GPa":[3,6], "bulk_per_run":"UNBOUND", "units":"nominal water wt.% only, frozen exact normalization absent",
                   "water":"nominal concentration cannot substitute per-run measured or postrun H2O",
                   "redox":"Fe valence and capsule partition unsupported",
                   "phases":"MAGEMin ig has liq/ol/cpx/opx/g; membership for exact per-run observations and calibration unbound",
                   "databases":"Installed R16 MAGEMin ig is candidate in lower-pressure overlap. Perple_X BL691 calibration unrelated to these charges; Melt(JH) is dry.",
                   "calibration":"P range overlap is necessary but exact hydrous KLB-1 experiment independent validation absent",
                   "observations":"abstract trends available; phases, analyses and exact matched run table not retrievable",
                   "licensing":"metadata only; no supplementary data redistribution authorized or performed"}),
        Chen=old_thermo["Chen"], Chen_verdict=old_thermo["verdict"], BurnMan=old_thermo["BurnMan"],
        comparison_errors="UNBOUNDED", hot_core="PROPOSED_INACTIVE", equilibria=0, M01=0)
    hydro = dict(contracts=[
        dict(upstream="conditional_crust_stock", downstream="terrain", join="SOURCE identity and owners, covered area and sign of datum"),
        dict(upstream="terrain", downstream="drainage_topology", join="tested typed parent and exact D12 support"),
        dict(upstream="terrain and drainage_topology", downstream="soil", join="requires matched grid/epoch, parent material, six WHC/Ksat layers, climate and physical water flux", outcome="UNKNOWN"),
        dict(upstream="soil, rivers and coast", downstream="ocean_boundary", join="requires authority for runoff flux, solute budget, stable coastline and geothermal/mixed-layer thermal boundary", outcome="UNKNOWN")],
        ocean_thermal_provider=dict(verdict="UNBOUND", product="ARCANA-native liquid-water in-situ temperature_K by wet cell, depth or pressure, and epoch",
               requirements=["SOURCE geometry and wet mask, vertical coordinate, datum", "scenario, pressure support, uncertainty and provenance",
                 "governed surface energy, geothermal lower boundary, initial heat/enthalpy, and climate/ocean coupling",
                 "freeze R16 liquid water and solutes; GSW pressure reference 101325 Pa"],
               reuse="GSW EOS only, never a temperature generator. Marine NEMO is an independent candidate if forcing is governed. ARCANA legacy tool also named NEMO is unrelated.",
               GDH1_reapplied=False, terrestrial_salinity_imported=False, inversions=0),
        physical_water_fluxes=False)
    report = dict(g49_E=g49, solver=solver(out,r13,r15,r16), climate=climate(climate_roots),
                  thermo=thermo, surface_ocean_contracts=hydro, physical_advances=0)
    (out / "audit.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")


if __name__ == "__main__":
    out,r13,r15,r16,*roots = map(Path, sys.argv[1:])
    audit(out,r13,r15,r16,roots)
