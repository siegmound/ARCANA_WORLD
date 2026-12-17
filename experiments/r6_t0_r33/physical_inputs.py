"""Recompute the available source forcing and bound the G2 approximation."""
from pathlib import Path
import math
import sys

import numpy as np

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent / "r6_t0_r31"))
from identity import REPO, read, sha, write
from arcana_worldsim.r6.shellset_mesh.feg import parse_feg
from experiments.plate58_deforming_explore_v1.g3_gpe_hydrostatic import column_hydrostatics, triangle_gpe_gradient_load

R32 = REPO.parent / "ARCANA_R6_T0_R32_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R32_20261218_NEW01"
SOURCE = REPO.parent / "ARCANA_WORLD_R6_GEOMETRY_R1_WORK"
FEG = "R6_PRE_ORBDATA_SHELLSET_T0_FEG_V1"
PRE = "R6_PRE_ORBDATA_SHELLSET_RUNTIME_PACKAGE_V1"
SCENARIO = "G2_G3_ARCANA_GRAVITY_GPE_SENSITIVITY.json"


def witnesses():
    regional = read(R32 / "regional.json")
    patch_case = read(R32 / "historical_inputs/SHELLSET_REGIONAL_CASE_20261118_01/CASE.json")
    meta = read(SOURCE / (PRE + ".json"))
    for name in (FEG+".feg", PRE+".dat", PRE+".json"):
        assert sha(SOURCE / name) == regional["source_sha256"][name]
    deck = parse_feg((SOURCE / (FEG + ".feg")).read_text(), mode="SHELLS_READY")
    contacts = regional["C028_C029"]["column_and_triangle_owners"]
    inter = [row for cell in contacts for row in cell["triangles"]]
    interior = [{"parent_id": row["parent_id"], "nodes": list(deck.elements[row["parent_id"]-1].node_ids)}
                for row in patch_case["elements"]]
    node_ids = {n for group in (inter, interior) for row in group for n in row["nodes"]}
    raw = {}
    field_order = meta["field_order"]
    assert field_order[0] == "node_id"
    with (SOURCE / (PRE + ".dat")).open() as stream:
        next(stream)
        for line in stream:
            node_id = int(line.split(maxsplit=1)[0])
            if node_id in node_ids:
                raw[node_id] = dict(zip(field_order, map(float, line.split()), strict=True))
    assert raw.keys() == node_ids
    return regional, deck, raw, interior, inter


def force_witness(deck, raw, triangles, reference, gravity):
    owned = sorted({n for e in triangles for n in e["nodes"]})
    elevations = {n: deck.nodes[n-1].elevation_m for n in owned}
    columns = {n: column_hydrostatics(raw[n], elevations[n], gravity_m_s2=gravity, reference_elevation_m=reference)
               for n in owned}
    gradients = []
    loads = np.zeros((len(owned), 2))
    loc = {n: i for i, n in enumerate(owned)}
    for e in triangles:
        ids = e["nodes"]
        xyz = [[deck.nodes[n-1].latitude_deg, deck.nodes[n-1].longitude_deg] for n in ids]
        forces, area, grad = triangle_gpe_gradient_load(xyz, [columns[n]["gpe_J_m2"] for n in ids])
        gradients.append({"parent": e["parent_id"], "gradient_magnitude_Pa": float(np.linalg.norm(grad)),
                          "facet_area_m2": area, "nodes": ids})
        for i, n in enumerate(ids):
            loads[loc[n]] += forces[i]
    p = [d["hydrostatic_normal_pressure_Pa"] for d in columns.values()]
    return {"reference_elevation_m": reference, "SOURCE_numerical_elevation_m": [min(elevations.values()), max(elevations.values())],
            "hydrostatic_required_normal_load_span_Pa": max(p)-min(p),
            "potential_moment_span_J_m2": float(np.ptp([r["gpe_J_m2"] for r in columns.values()])),
            "gradients": gradients, "east_north_conditional_force_l2_N": float(np.linalg.norm(loads)),
            "force_qualified": False, "boundary_traction_Pa": None, "basal_reference_flow_m_s": None,
            "basal_normal_support_Pa": None}


def g2(raw, interior, alternative):
    ids = {x for e in interior for x in e["nodes"]}
    rows = [raw[i] for i in ids]
    gravity = alternative["gravity_m_s2"]
    max_p_crust = max(r["crust_thickness_m"]*r["crust_density_kg_m3"]*gravity for r in rows)
    max_p_mantle = max((r["crust_thickness_m"]*r["crust_density_kg_m3"] +
                        r["mantle_lithosphere_thickness_m"]*r["mantle_density_kg_m3"])*gravity for r in rows)
    candidates = alternative["G2_earth_analogue_reference"]
    lab = candidates["crust"]["temperature_interval_k"]
    highest = max(r["moho_temperature_k"] for r in rows)
    n_c, n_m = candidates["crust"]["n"], candidates["mantle"]["n"]
    e_c, e_m = 1/n_c, 1/n_m
    # In log stress versus log rate, only slopes matter after matching each
    # intercept by layer at the geometric midpoint. The minimax bound is
    # invariant under a common change in the dimensional rate convention.
    common = 0.5*(e_c+e_m)
    floors = [{"width_decades": width, "best_endpoint_worst_stress_factor": 10**(width*abs(e_c-e_m)/4)}
              for width in (2, 4, 8)]
    return {"status": "BLOCKED_LOCAL_STRENGTH_BRANCHES_AND_SOLVER_BINDING",
            "source_P_lithostatic_Pa_cold_reference_ignores_dynamic_and_pore": [0., max_p_crust, max_p_mantle],
            "highest_crust_T_K": highest, "quartzite_temperature_range_K": lab,
            "crust_max_T_shortfall_to_calibration_K": lab[0]-highest,
            "mantle_T_range_K": [min(r["moho_temperature_k"] for r in rows), max(r["lab_temperature_k"] for r in rows)],
            "dry_olivine_candidate": candidates["mantle"],
            "shells_common_exponent": {"creep_branch_formula": "strain_rate=Aeff*stress**n*exp(-(E+P*V)/(R*T))",
                                        "nominal_separate_n": [n_c, n_m], "slope_only_minimax_e": common,
                                        "best_case_approximation": floors, "assigned_eCreep": None,
                                        "limitation": "Geometric-midpoint per-layer matching bounds only the slope error over an illustrative log rate width. Actual interval, stress convention, rheology, brittle cap and field fugacity remain unbound."},
            "source_reference": ["https://doi.org/10.1029/2018JB016226", "https://doi.org/10.1029/2018JB015853"],
            "unassigned": ["crustal and mantle lithology", "field rate and stress domain or bounded incoming force",
                           "creep parameters with lab applicability and explicit invariant conversion",
                           "porosity/fluid pressure or dry authority and Biot where relevant",
                           "cohesion/friction and observed strength envelope across the brittle-to-ductile transition"]}


def audit():
    regional, deck, pre, interior, contact = witnesses()
    policy = read(REPO / "experiments/plate58_deforming_explore_v1" / SCENARIO)
    gravity, reference = policy["gravity_m_s2"], policy["reference_elevation_m"]
    assert gravity == 9.82 and reference == -200000 and not policy["FEG_elevation_source_physically_qualified"]
    alternate_reference = -150000  # explicit sensitivity only, outside the lithosphere
    pressure_source = read(SOURCE / (FEG + ".json"))
    assert pressure_source["nodal_fields"]["elevation_m"]["authority"] == "NUMERICAL_DERIVED_SUPPORT"
    alternatives = {name: [force_witness(deck, pre, group, level, gravity)
                           for level in (reference, alternate_reference)]
                    for name, group in (("plate5", interior), ("C028_C029", contact))}
    return {"status": "GPE_NONZERO_CONDITIONAL__PHYSICAL_FORCE_AND_RHEOLOGY_UNBOUND",
            "source_R32_regional_sha256": sha(R32/"regional.json"), "gravity_m_s2": gravity,
            "analogue_compensation_reference_m": [reference, alternate_reference], "GPE_is_diagnostic": True,
            "selection": "Plate 5 interior as moving material patch. C028/C029 adds unresolved contact and relative-motion transmission.",
            "columns": alternatives, "G2": g2(pre, interior, policy),
            "G3": {"observed_5_11_opening_m_year": regional["C028_C029"]["boundary"]["kinematic_descriptor"]["relative_normal_velocity_m_per_year"],
                   "rigid_Euler_interior_strain": 0.0, "source_reference": "https://doi.org/10.1029/2007JB005460",
                   "smallest_decision": [
                       "Provide or ratify a source-supported elevation/loading meaning and one normal basal support law with a mantle flow/shear reference.",
                       "Supply a consistently owned cut-traction or differential velocity from the enclosing continuum and its expiry, with a work/torque audit. Assign one GPE owner.",
                       "Co-ratify the local strength envelope and rates across both layers. The current native alternative needs a verified common-exponent error budget or an already qualified two-law provider.",
                   ]},
            "GPE_ownership": "Original SHELLS Fixed/Squeez or a justified external exclusive term; one owner per contribution.",
            "eligible_for_regional_solve": False}


if __name__ == "__main__":
    write(Path(sys.argv[1]), audit())
