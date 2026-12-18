"""Resolve the source scope and calculate conditional G2/G3 witnesses for R34."""
from collections import Counter
import math
from pathlib import Path
import sys

import numpy as np

from native_cases import CODE, REPO, R33_FAIR, read, sha, write
from physical_inputs import FEG, PRE, SOURCE, R32, g2, witnesses
from arcana_worldsim.r6.repository_context import resolve_external_payload_path
from arcana_worldsim.r6.shellset_mesh.adapter import PARTITION_MANIFEST, load_canonical_mesh
from experiments.plate58_deforming_explore_v1.g3_gpe_hydrostatic import column_hydrostatics, triangle_gpe_gradient_load
from experiments.plate58_deforming_explore_v1.spherical_exterior import frames_and_cartesian, spherical_triangle_area

G = 9.82
RADIUS = 6371000.
ROOT = REPO.parent/"ARCANA_WORLD_EVIDENCE/R6"


def bounds(values):
    values = tuple(values)
    return [float(min(values)), float(max(values))]


def partition():
    pin = read(SOURCE/PARTITION_MANIFEST)["payload"]
    with np.load(resolve_external_payload_path(SOURCE, pin["path"]), allow_pickle=False) as data:
        cells = list(zip(data["face_row"], data["face_col"], strict=True))
    mesh = load_canonical_mesh(SOURCE)
    domains = {}
    for size, r0, c0 in ((2,92,30),(4,91,29),(8,89,27),(16,85,23)):
        ids = [t for i, (row,col) in enumerate(cells)
               if r0 <= row < r0+size and c0 <= col < c0+size
               for t in mesh.parent_face_triangles[i]]
        counts = Counter(int(mesh.triangle_plate_id[t-1]) for t in ids)
        plate = {t: tuple(map(int, mesh.triangles[t-1])) for t in ids if mesh.triangle_plate_id[t-1] == 5}
        domains[size] = (plate, dict(sorted(counts.items())))
    return domains


def pre_for_nodes(nodes):
    field_order = read(SOURCE/(PRE+".json"))["field_order"]
    raw = {}
    with (SOURCE/(PRE+".dat")).open() as stream:
        next(stream)
        for line in stream:
            node_id = int(line.split(maxsplit=1)[0])
            if node_id in nodes:
                raw[node_id] = dict(zip(field_order,map(float,line.split()),strict=True))
    assert raw.keys() == nodes
    return raw


def nested_load(deck, pre, tris, references):
    ids = sorted({n for t in tris.values() for n in t})
    loc = {n:i for i,n in enumerate(ids)}
    lat_lon = np.array([[deck.nodes[n-1].latitude_deg, deck.nodes[n-1].longitude_deg] for n in ids])
    elevations = {n: deck.nodes[n-1].elevation_m for n in ids}
    xyz, radial, east, north = frames_and_cartesian(lat_lon, RADIUS)
    edge_counts = Counter(tuple(sorted((a,b))) for i,j,k in tris.values() for a,b in ((i,j),(j,k),(k,i)))
    assert max(edge_counts.values()) == 2
    cut = [e for e,count in sorted(edge_counts.items()) if count == 1]
    perimeter = sum(RADIUS*math.atan2(np.linalg.norm(np.cross(radial[loc[a]],radial[loc[b]])),
                                      radial[loc[a]]@radial[loc[b]]) for a,b in cut)
    exact_area = sum(spherical_triangle_area(radial[[loc[n] for n in t]], RADIUS) for t in tris.values())
    base = min(elevations[n]-pre[n]["crust_thickness_m"]-pre[n]["mantle_lithosphere_thickness_m"] for n in ids)
    rows = []
    for z in references:
        if z >= base:
            rows.append({"reference_m":z, "status":"REJECT_INTERSECTS_LITHOSPHERE"})
            continue
        columns = {n:column_hydrostatics(pre[n],elevations[n],gravity_m_s2=G,reference_elevation_m=z) for n in ids}
        nodal = np.zeros((len(ids),2))
        grad = []
        for t in tris.values():
            ix = [loc[n] for n in t]
            force, _, gradient = triangle_gpe_gradient_load(lat_lon[ix], [columns[n]["gpe_J_m2"] for n in t])
            nodal[ix] += force
            grad.append(np.linalg.norm(gradient))
        force = east*nodal[:,0,None]+north*nodal[:,1,None]
        resultant = np.sum(force,axis=0)
        torque = np.cross(xyz,force).sum(axis=0)
        pressure = bounds(c["hydrostatic_normal_pressure_Pa"] for c in columns.values())
        moment = bounds(c["gpe_J_m2"] for c in columns.values())
        rows.append({"reference_m":z, "support_pressure_Pa":pressure, "pressure_span_Pa":pressure[1]-pressure[0],
                     "GPE_J_m2":moment, "gradient_Pa":bounds(grad),
                     "net_force_N":resultant.tolist(), "net_torque_N_m":torque.tolist(),
                     "cut_load_uniform_max_norm_lower_bound_N_m":float(max(np.linalg.norm(resultant)/perimeter,
                                                                             np.linalg.norm(torque)/(RADIUS*perimeter))),
                     "work_W_per_1_mm_yr_max_speed_upper_bound":float(np.linalg.norm(force,axis=1).sum()*1e-3/31557600)})
    return {"node_count":len(ids),"triangle_count":len(tris),"cut_edge_count":len(cut),
            "source_triangles":sorted(tris),"cut_node_pairs":cut,"cut_length_m":perimeter,
            "spherical_area_m2":exact_area,"FEG_elevation_m":bounds(elevations.values()),
            "deepest_lithosphere_base_elevation_m":base,"reference_sensitivity":rows}


def reference_inventory(deck, pre, tris):
    # Populate the R33 G4 state shape from PRE. The radial sectors here
    # are piecewise constant horizontally, with nodal arithmetic means.
    rows = []
    x, w = np.polynomial.legendre.leggauss(3)
    for t, ids in sorted(tris.items()):
        vertices = [deck.nodes[n-1] for n in ids]
        ll = [[v.latitude_deg,v.longitude_deg] for v in vertices]
        _, radial, _, _ = frames_and_cartesian(ll,RADIUS)
        area = spherical_triangle_area(radial,RADIUS)
        roof = RADIUS+sum(v.elevation_m for v in vertices)/3
        layers = []
        for layer, material in ((1,"crust"),(2,"mantle")):
            z0,z1 = [sum(pre[n][f"layer{layer}_z{i}_m"] for n in ids)/3 for i in (0,1)]
            rho = sum(pre[n][f"{material}_density_kg_m3"] for n in ids)/3
            depth = (z0+z1)/2+(z1-z0)/2*x
            surface_measure = (roof-depth)**2
            volume = area/RADIUS**2 * (z1-z0)/2 * (w@surface_measure)
            thermal = [sum(temperature(pre[n],layer,float(d)) for n in ids)/3 for d in depth]
            layers.append({"reference_role":material,"thickness_m":z1-z0,"density_kg_m3":rho,
                           "area_weighted_volume_m3":float(volume),"reference_mass_kg":float(rho*volume),
                           "volume_mean_temperature_K":float((w*surface_measure)@thermal/(w@surface_measure))})
        rows.append({"triangle":t,"surface_radius_m":roof,"area_on_reference_sphere_m2":area,"layers":layers})
    return {"scope":"numerical PRE and FEG witness, pending physical surface, EOS and rheology admission",
            "state_shape":"two radial layers in an eight-triangle moving material patch","cells":rows,
            "reference_layer_mass_kg":[math.fsum(r["layers"][i]["reference_mass_kg"] for r in rows) for i in (0,1)]}


def historical_scope(nodes, elements):
    root = ROOT/"R6_G15R_CORRECTED_REGIONAL_20261128_NEW01"
    idx = root/"ACCEPTED_REGIONAL_CHECKPOINT_INDEX_NEW03.json"
    first = read(idx)["providers"]["CSR"][0]
    companion = root/"CHECKPOINT_COMPANIONS"/Path(first["companion"]).name
    assert sha(companion) == first["companion_sha256"]
    pin = read(companion)
    checkpoint = root/Path(first["path"]).name
    assert sha(checkpoint/"MANIFEST.json") == first["pin"] == pin["checkpoint_manifest_sha256"]
    for name in ("geometry.json","mechanical.npz","controlled.bcs","regional.in","runtime.control"):
        assert sha(checkpoint/name) == pin["complete_checkpoint_file_hashes"][name]
    state = read(checkpoint/"geometry.json")["state"]
    with np.load(checkpoint/"mechanical.npz",allow_pickle=False) as data:
        fields = sorted(data.files)
    return {"checkpoint_sha256":first["pin"],"companion_sha256":first["companion_sha256"],
            "experimental_region_nodes":len(state["node_parent_ids"]),
            "experimental_region_elements":len(state["element_parent_ids"]),
            "R34_node_overlap":sorted(set(state["node_parent_ids"]) & nodes),
            "R34_element_overlap":sorted(set(state["element_parent_ids"]) & elements),
            "same_regions":set(state["element_parent_ids"])==elements,
            "native_experimental_fields":fields,"physical_acceptance":pin["physical_acceptance"],
            "native_runtime_sha256":pin["source_and_ABI"]["exe_sha256"],
            "source_and_abi":{k:v for k,v in pin["source_and_ABI"].items() if k != "argv"},
            "admitted_as_cut_or_basal_authority":False}


def temperature(pre, layer, depth):
    suffix = f"layer{layer}"
    local = depth-pre[suffix+"_z0_m"]
    c = [pre[f"{suffix}_{k}"] for k in ("c3_k_m3","c2_k_m2","c1_k_m","c0_k")]
    return float(np.polyval(c,local))


def reference_materials(pre, interior):
    c06 = ROOT/"R6_THERMO_C06_REGIONAL_MATERIAL_HYPOTHESIS_NEW01/GEOLOGICAL_SOURCE_AUTHORITY.json"
    m04 = ROOT/"R6_THERMO_M04_EXACT_MATERIAL_LIBRARY_NEW01/LIBRARY.json"
    old = R33_FAIR/"physical_inputs.json"
    law = read(old)["columns"]["plate5"]
    assert not any(row["force_qualified"] for row in law)
    law_meta = read(REPO/"experiments/plate58_deforming_explore_v1/G2_G3_ARCANA_GRAVITY_GPE_SENSITIVITY.json")
    old_fit = g2(pre, interior, law_meta)
    ids = sorted({n for e in interior for n in e["nodes"]})
    columns = []
    for n in ids:
        p = pre[n]
        rho_c, rho_m = p["crust_density_kg_m3"],p["mantle_density_kg_m3"]
        moho, lab = p["crust_thickness_m"],p["lab_depth_m"]
        assert abs(temperature(p,1,moho)-temperature(p,2,moho)) < 1e-8
        assert abs(temperature(p,2,lab)-p["lab_temperature_k"]) < 1e-8
        out = []
        for depth in sorted(set([0.,5000.,10000.,15000.,20000.,25000.,moho,40000.,50000.,60000.,70000.,lab])):
            layer = 1 if depth <= moho else 2
            pressure = G*(rho_c*min(depth,moho)+rho_m*max(depth-moho,0))
            t = temperature(p,layer,depth)
            if pressure == 0:
                friction = None
            else:
                dry = pressure/1e6
                wet = (pressure-G*p["rho_water_kg_m3"]*depth)/1e6
                # Conditional sliding shear at a fault whose normal stress is
                # lithostatic. Neither fault orientation nor pore pressure is assigned.
                friction = [(0.85*s if s<=200 else .6*s+50) if 5<=s<=1700 else None for s in (wet,dry)]
            out.append({"depth_m":depth,"pressure_Pa":pressure,"temperature_K":t,
                        "Byerlee_hydrostatic_pore_then_zero_pore_shear_MPa":friction})
        # Solve the exact local thermal polynomial within the mantle.
        lo,hi = moho,lab
        for _ in range(45):
            mid=(lo+hi)/2
            if temperature(p,2,mid) < 1373:
                lo=mid
            else:
                hi=mid
        depth_at_1373 = (lo+hi)/2
        columns.append({"node":n,"PRE_crust_m":moho,"PRE_lab_m":lab,"PRE_rho_kg_m3":[rho_c,rho_m],
                        "PRE_cp_J_kg_K":[p["crust_cp_j_kg_k"],p["mantle_cp_j_kg_k"]],
                        "roles":[int(p["crust_material_code"]),int(p["mantle_material_code"])],
                        "samples":out,"at_1373K_mantle":{"depth_m":depth_at_1373,
                            "pressure_Pa":G*(rho_c*moho+rho_m*(depth_at_1373-moho))}})
    c06_data = read(c06)
    natural = {"source":"https://doi.org/10.1029/2020JB021302",
               "conditional_low_pressure_wet_quartz":{"n":3.5,"n_uncertainty":0.2,"Q_kJ_mol":118,
                     "Q_uncertainty":5,"V_cm3_mol":2.59,"V_uncertainty":2.45},
               "independent_Ruby_Gap":{"differential_stress_MPa":[16,70],
                      "old_minimum_rate_estimates_s_inverse":[1e-15,5e-14]},
               "water_and_quartz_control_required":True}
    fit = old_fit["shells_common_exponent"]
    # Refit the slope minimax with the low-P natural quartz uncertainty and
    # compare the independent dry diabase candidate in the same mathematical norm.
    for name, n0, n1 in (("natural_wet_quartz_nominal",3.5,3.5),("natural_wet_quartz_uncertainty",3.3,3.7),
                         ("dry_diabase_nominal",4.7,4.7),("all_nominal_candidates",3.5,4.7)):
        slopes = [1/n0,1/n1,1/3.5]
        spread = max(slopes)-min(slopes)
        fit[name] = {"minimax_e":(max(slopes)+min(slopes))/2,
                     "optimistic_stress_error_factor_over_2_4_8_decades":[10**(w*spread/4) for w in (2,4,8)]}
    return old_fit | {"columns":columns,"natural_wet_quartz":natural,
            "calibrations":{"wet_quartz_pressure_dependent":"https://doi.org/10.1029/2018JB016226",
               "dry_diabase":{"source":"https://doi.org/10.1029/97JB02671","n":4.7,"n_uncertainty":0.6,
                              "Q_kJ_mol":485,"Q_uncertainty":30,"assignment":None,"Columbia_prefactor_MPa_power_per_s":[80,300],
                              "Maryland_prefactor_MPa_power_per_s":8},
               "dry_olivine_volume":{"source":"https://doi.org/10.1029/2018JB015853","V_cm3_mol":[10,20],
                                     "fixed_T_K":1373,"fixed_rate_s_inverse":1e-5,"P_Pa":[1.8e9,8.8e9],
                                     "source_joint_PT_overlap":False},
               "sliding_friction":"https://doi.org/10.1007/BF00876528"},
            "C06":{"sha256":sha(c06),"regional_node_overlap":{k:sorted(set(map(int,v["nodes"])) & set(ids))
                                                            for k,v in c06_data["regions"].items()},
                   "physical_assignments":c06_data["physical_material_assignments"]},
            "M04":{"sha256":sha(m04),"scope":read(m04)["scope"],"interpolation":read(m04)["interpolation_authorized"]},
            "layer_envelope":{"brittle":"Byerlee sliding analogue on supported effective normal stress; both pore assumptions conditional.",
                "ductile":"edot=A*fH2O**m*stress**n*exp(-(Q+PV)/(R*T)), using differential stress and consistent units.",
                "transition":"Compare on the same invariant only after rock, failure plane, grain size, pore and rate are constrained.",
                "transition_depth_m":None,"assigned_common_exponent":None,"complete_field_fit":False}}


def audit():
    prior,deck,_,original,_ = witnesses()
    spans = partition()
    assert set(spans[2][0]) == {t["parent_id"] for t in original}
    assert all(spans[2][0][t["parent_id"]] == tuple(t["nodes"]) for t in original)
    p = pre_for_nodes({n for group,_ in spans.values() for t in group.values() for n in t})
    force = {str(size): nested_load(deck,p,tris,(-200000.,-150000.,-100000.)) | {"unclipped_plate_counts":counts}
             for size,(tris,counts) in spans.items()}
    node_ids = {n for t in spans[2][0].values() for n in t}
    g15 = historical_scope(node_ids,set(spans[2][0]))
    source_case = R32/"historical_inputs/SHELLSET_REGIONAL_CASE_20261118_01/CASE.json"
    regional = read(source_case)
    role = read(SOURCE/(FEG+".json"))["nodal_fields"]["elevation_m"]["authority"]
    assert role == "NUMERICAL_DERIVED_SUPPORT"
    result = {"scope":"R34 SOURCE_CALIBRATED_ORIGINAL_ARCANA / P1-B", "status":"BLOCKED_PHYSICAL_G2_G3",
              "source":{"case_sha256":sha(source_case),"inherited_sha256":prior["source_sha256"],"elevation_authority":role,
                        "epoch_Ma":regional["time_age_ma"],"reference_radius_m":RADIUS,"reference_gravity_m_s2":G},
              "G2":reference_materials(p,original),
              "G3":{"nested_plate5_interior":force,"G15R":g15,
                    "external_GPE_owner":"One external P1 term in this diagnostic family, zero SHELLS Fixed/Squeez evaluations.",
                    "admissible_production_GPE_alternative":"Keep native Fixed/Squeez exclusively once physical inputs and its closure are qualified.",
                    "physical_GPE_owner":None,"basal_normal":None,"mantle_reference_flow":None,"lateral_field":None,"expiry":None,
                    "basal_Couette_proposed_units":"t_b=-K(u_plate-u_mantle); K=eta/H>=0, work on relative motion=-K|du|^2.",
                    "basal_sensitivity_Pa_per_1_mm_yr_and_1e15_Pa_s_m":1e12/31557600,
                    "work_per_rate_bound":"Cauchy upper bound at prescribed max nodal speed; no velocity assigned."},
              "regional_run":{"nodes":sorted(node_ids),"elements":sorted(spans[2][0]),"boundary":"moving closed material patch",
                   "numerical_initial_inventory":reference_inventory(deck,p,spans[2][0]),
                   "operator_sha256":sha(CODE.parent/"r6_t0_r33/material_step.py"),
                   "physical_initial_state":None,"T1_checkpoint":None,"derived_dt_s":None,
                   "minimum_positive_bounds_s":{"forcing":None,"constitutive":None,"geometry":None,"stability":None,
                                                "contact_event":None,"truncation":None,"historical_ceiling":315576000},
                   "numeric_proposal_only":{"budget":{"cpu":1,"wall_s":600,"PSS_GiB":16},
                      "G4_code_replay": "reuse R33 identical state codec, G4 geometry, conservative mass and signed energy",
                      "comparison_to_R33_fixture": "fixture tolerance does not set the physical truncation or work budget"},
                   "authorial_decision":{"preferred":"Plate 5 nested, calibrate fault/load and composition at identical support.",
                       "alternative":"Equivalent measured cut kinematics plus reaction work and independently bound normal/shear; no need to identify every traction without its work.",
                       "required_submission":"Bind one coupled source-coordinate interface trace and its errors/expiry, plus matched local strength and thermodynamic domains. The actual intervals then determine fit and timestep.",
                       "minimal_parent": "Use the same-plate 4×4 parent and pass signed work, torque and restriction onto the central 2×2 cut. Bind either measured inflow velocity with reaction accounting or an independently qualified enclosing traction field.",
                       "calibration_choice": "Submit composition and phases for the two PRE roles, water activity and pore pressure intervals, then choose a validated common-exponent projection or an independently qualified two-law implementation."}},
              "CANON_R_G_SCOPE":"PASS","T0_R_D":"CLOSED_1_OF_8","physical_T1":None,"physical_invocations":0,
              "M01":0,"WORLD_HISTORY_advances":0}
    return result


if __name__ == "__main__":
    write(Path(sys.argv[1]),audit())
