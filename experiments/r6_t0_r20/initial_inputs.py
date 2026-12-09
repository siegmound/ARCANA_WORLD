"""Bind T0 input dossiers without selecting a climate, ocean, or elemental scenario."""
import json
import math
from pathlib import Path
import sys

from reconcile import PIN, R13, R16, R19, digest, load, sealed
from remap import R11

REPO = Path(__file__).resolve().parents[2]

def main(output, r11, r12, r13, r16, r19):
    files = {
        "geography": sealed(r11, "geography/geography.json", R11),
        "gravity": sealed(r12, "gravity_certificate.json", PIN["R12_manifest"]),
        "allocation": sealed(r12, "ensemble_retry/ensemble.json", PIN["R12_manifest"]),
        "physics": sealed(r12, "physics.json", PIN["R12_manifest"]),
        "surface": sealed(r13, "wip/surface_retry/surface.json", R13),
        "PRE": sealed(r13, "resume/static_final/static_audit.json", R13),
        "GSW": sealed(r16, "bindings_final/gsw/result.json", R16),
        "R19": sealed(r19, "T0_final.json", R19),
    }
    source = {
        "planetary_design": REPO / "R6_INITIAL_WORLD_PHYSICAL_SPECIFICATION.json",
        "PRE_authority": REPO / "R6_PRE_ORBDATA_HEAT_FLOW_RIDGE_AND_RUNTIME_CLOSURE.json",
        "D12_authority": REPO / "R6_T0_B_PANGAEA_LIKE_V2_OCEAN_SURFACE_CLOSURE.json",
        "Newtonian_authority": REPO / "docs/arcana/R6_T0_NEWTONIAN_EARTH_LIKE_AUTHOR_SELECTION_20261129.md",
    }
    g = load(files["gravity"])
    if g["verdict"] != "PASS" or (g["R_reference_m"], g["g_Newtonian_m_s2"], g["derived_mass_total_kg"]) != (6371000, 9.82, 5.972016160795889e24):
        raise ValueError("Noncanonical Newtonian planetary constants")
    surface = load(files["surface"])
    ocean = load(files["GSW"])
    stocks = {f'{r["family"]}_{r["variant"]}': r["result"] for r in load(files["allocation"])["rows"]}
    if len(stocks) != 6 or ocean["physical_admission"]:
        raise ValueError("Unexpected ocean stock scope")
    candidates = []
    for case in ocean["cases"]:
        key = case["case"]
        atm = stocks[key]["allocation_kg_per_kg"]["atmosphere"]
        gas_elements = {a: b*g["derived_mass_total_kg"] for a,b in atm.items() if b}
        if abs(math.fsum(gas_elements.values()) / case["air_kg"] - 1.) > 1e-12:
            raise ValueError("Atmospheric owner stock mismatch")
        candidates.append({"id": key, "liquid_water_kg": case["liquid_water_kg"], "solutes_kg": case["solutes_kg"],
            "dry_air_elements_kg": gas_elements, "dry_air_kg": case["air_kg"], "analytic_ocean": case["spherical"],
            "dry_air_pressure_Pa": case["spherical"]["dry_air_at_sea_Pa"],
            "absolute_salinity_reference_g_kg": case["reference_SA_g_kg"],
            "speciation": "UNKNOWN; R13 ideal dry N2/O2/Ar is a candidate envelope",
            "model_initialization": None})
    old = load(files["R19"])
    pre = load(files["PRE"])["thermal"]
    phys = load(files["physics"])
    pre_fields = ("layer", "depth_m", "heat_W_m3", "heat_W_m2", "upward_flux_W_m2", "steady_residual_W_m2",
                  "declared_storage_W_m2")
    columns = [{"node": c["node"], "support": c["support"], "owner": c["PRE_owner"],
                "layers": [{k: layer.get(k) for k in pre_fields} for layer in c["layers"]]} for c in pre["columns"]]
    result = {
        "authorities_sha256": {k: digest(v) for k, v in (files | source).items()},
        "source_commit": g["source_commit"],
        "canon_R_G": {"R_m": g["R_reference_m"], "g_m_s2": g["g_Newtonian_m_s2"], "M_kg": g["derived_mass_total_kg"]},
        "authorial_design": load(source["planetary_design"])["planetary_baseline"],
        "candidate_phase_and_loads": {"ocean_reference_temperature_K": ocean["temperature_K"], "air_scope": surface["air_scope"],
            "OCEAN_SHORELINE_OPEN_m": ocean["shoreline_open_m"], "G43_sha256": pre["G43_sha256"], "PRE_column_ledger": columns,
            "GSW_version": ocean["GSW_version"], "R19_conversions_reused": 18, "R16_inversions_repeated": 0},
        "candidates": candidates, "selected_case": None,
        "exoplasim_input_scope": {"grid": "T21 32x64 remap diagnostic with T42 comparator; no spectral or binary coast assignment",
            "ready": ["Newtonian reference geometry", "conditional land and wet areas", "conditional rock datum and first moments", "authorial rotation and orbit"],
            "unknown": ["T0 instellation and stellar spectrum", "physical partial pressures including H2O and greenhouse gases",
                        "humidity, column temperature and wind, surface and sea ice initial state", "vertical radiative structure and constrained surface fluxes"]},
        "nemo_input_scope": {"grid": "C1D_PAPA uses one upstream column only; physical ARCANA wet mesh unselected",
            "ready": ["candidate global ocean water and solutes", "conditional SOURCE bathymetry", "GSW marine thermodynamic conversion contract"],
            "unknown": ["local wet volumes, free surface and horizon", "T/S vertical initial profiles", "boundary stress, radiation, heat, freshwater and salt fluxes"]},
        "T0_M": {"root": old["dependencies"][1], "currently_certifiable": ["coordinates and support IDs", "SOURCE masks/geometry",
            "P2 frame at its ratified support", "PRE and G43 conditional columns with explicit endpoint and layer ownership"],
            "admission": "Require product-specific local 3D P-T-X, phase, pressure datum, density, rheology and independently qualified operators. No radial extrapolation."},
        "T0_C": {"active": False, "interfaces": [
            {"pair": "Atmosphere and ocean/land", "transfer": "water kg, enthalpy J, traction N and work J over identical interval",
             "law": "Integrate on common oriented face/time measure; signed sums plus declared storage/external terms close. Preserve latent/sensible/radiative signs."},
            {"pair": "Ocean and solid/river", "transfer": "water, salt and dissolved components in kg; heat and mechanical work in J",
             "law": "Match wet masks, tracer definitions and conservative source weights; represent open-boundary and free-surface terms explicitly."},
            {"pair": "Resolved mantle and PRE OneBar", "transfer": "traction, torque, work and heat",
             "law": "Disjoint resolved and column support, adjoint trace/scatter and action-reaction; unknown terms fail admission."}],
            "gate": "Both endpoint authorities and clocks, matching masks and signs, independent conservation, causal HistoryStore checkpoint and explicit error budgets required"},
        "G43_absolute_temperature_and_mantle_field": "UNKNOWN",
        "T0_R_D": old["T0_R_D"], "Deep": old["Deep"], "T0_CMB": "UNKNOWN",
        "PRE_power_compatibility": {"R12_owner_power_ledger": phys["thermal"]["heat"],
            "rule": "R14 source powers may replace an independently bound alternative ledger for identical owners. PRE layer volumetric production, storage and boundary flux require a new allocation and energy closure. R14 power cannot be added to PRE layer sources or directly interpreted as surface heat flux."},
    }
    with output.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")

if __name__ == "__main__":
    main(*(Path(value).resolve() for value in sys.argv[1:]))
