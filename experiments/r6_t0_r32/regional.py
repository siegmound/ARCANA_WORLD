"""Reconcile the exact C028/C029 candidate with the sealed single-plate case."""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r31"))
from identity import REPO, read, sha, write

from arcana_worldsim.r6.repository_context import resolve_external_payload_path
from arcana_worldsim.r6.shellset_mesh.adapter import load_canonical_mesh
from arcana_worldsim.r6.shellset_mesh.coordinates import rotation_matrices, _unit_vectors
from arcana_worldsim.r6.shellset_mesh.feg import parse_feg

EVIDENCE = REPO.parent / "ARCANA_WORLD_EVIDENCE/R6"
RECOVERED = EVIDENCE / "FIRST_PHYSICAL_GEODYNAMICS_20261103_01/audit03"
SHELL = EVIDENCE / "SHELLSET_REGIONAL_CASE_20261118_01"
SMOKE = EVIDENCE / "SHELLSET_G2_G3_SMOKE_20261118_01"
SOURCE = REPO.parent / "ARCANA_WORLD_R6_GEOMETRY_R1_WORK"
BOUNDARY = REPO / "outputs/r6_b5_plate_support_topology_qualification/B5_BOUNDARY_CONTRACT.json"
ID = "R6BND-T0-3eb57747e6f0a3f3305f"


def inventory(root):
    manifest = root / "MANIFEST.json"
    hashes = read(manifest)["files"]
    assert {str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()} == (set(hashes) | {"MANIFEST.json"})
    assert all(sha(root / p) == digest for p, digest in hashes.items())
    return sha(manifest)


def grid_support():
    boundary = next(d for d in read(BOUNDARY)["descriptors"] if d["boundary_id"] == ID)
    assert boundary["adjacent_plate_ids"] == [5, 11]
    mesh = load_canonical_mesh(SOURCE)
    part = read(SOURCE / "R6_T0_VECTOR_PLATE_PARTITION_MANIFEST.json")["payload"]
    payload = resolve_external_payload_path(SOURCE, part["path"])
    with np.load(payload) as data:
        index = {x: i for i, x in enumerate(zip(data["face_row"], data["face_col"]))}
    cells = [(91, 28), (91, 29)]
    contacts = []
    for row, col in cells:
        face = index[row, col]
        triangles = mesh.parent_face_triangles[face]
        plates = sorted({int(mesh.triangle_plate_id[i - 1]) for i in triangles})
        contacts.append({"support_id": f"R6G1D-R{row:03d}-C{col:03d}", "plate_ids": plates,
                         "triangles": [{"parent_id": i, "nodes": mesh.triangles[i - 1].tolist()} for i in triangles]})
    assert sorted(x["plate_ids"][0] for x in contacts) == [5, 11]
    joined = [i["nodes"] for c in contacts for i in c["triangles"] if set(boundary["endpoint_node_ids"]) <= set(i["nodes"])]
    assert len(joined) == 2

    case = read(SHELL / "CASE.json")
    feg = parse_feg((SHELL / "regional.feg").read_text(), mode="SHELLS_READY")
    lookup = {row["local_id"]: row["parent_id"] for row in case["nodes"]}
    assert len(feg.nodes) == 9 and len(feg.elements) == 8 and not feg.faults
    for element, row in zip(feg.elements, case["elements"], strict=True):
        parent_nodes = tuple(mesh.triangles[row["parent_id"] - 1])
        assert tuple(lookup[i] for i in element.node_ids) == parent_nodes
        assert int(mesh.triangle_plate_id[row["parent_id"] - 1]) == 5
    assert not set(lookup.values()) & {node for pair in mesh.boundary_edge_nodes for node in pair}
    assert [row["local_id"] for row in case["nodes"] if row["boundary_tag"] == "REGIONAL_CUT"] == sorted(case["perimeter_local_ids"])
    for filename, digest in case["source_sha256"].items():
        assert sha(SOURCE / filename) == digest, filename
    euler_file = SOURCE / "R6_T0_CANONICAL_PLATE_KINEMATICS.json"
    constants = {i["plate_id"]: np.array(i["euler_vector_rad_per_year"]) for i in read(euler_file)["plates"]}
    rotation, _ = rotation_matrices()
    ll = np.array([row["canonical_lat_lon_deg"] for row in case["nodes"]])
    ll_runtime = np.radians([row["runtime_lat_lon_deg"] for row in case["nodes"]])
    xyz = _unit_vectors(ll)
    u = np.cross(constants[5], xyz) @ rotation.T * 6371000/31557600
    lat, lon = ll_runtime.T
    south = np.column_stack((np.sin(lat)*np.cos(lon), np.sin(lat)*np.sin(lon), -np.cos(lat)))
    east = np.column_stack((-np.sin(lon), np.cos(lon), np.zeros_like(lat)))
    components = np.column_stack((np.sum(u*south, axis=1), np.sum(u*east, axis=1)))
    old = np.array([row["candidate_euler_south_east_m_s"] for row in case["nodes"]])
    assert np.max(abs(components - old)) < 1e-18
    pre = [row["PRE"] for row in case["nodes"]]
    assert all(i["mixed_support"] == 0 for i in pre)
    return {
        "C028_C029": {
            "status": "G1_NUMERICAL_SUPPORT_BOUND__DEFORMING_CONTACT_OPEN",
            "boundary": boundary, "column_and_triangle_owners": contacts,
            "Euler_rad_per_year_by_plate": {str(k): constants[k].tolist() for k in (5, 11)},
            "deformation_width_m": None, "physical_contact_geometry": None, "physical_contact_law": None,
        },
        "plate_5_patch": {
            "status": "G1_PASS_SOURCE_GEOMETRY_AND_PRE_SUPPORT",
            "cells": case["cells"], "area_m2": case["total_area_m2"],
            "nodes": [{k: row[k] for k in ("local_id", "parent_id", "canonical_lat_lon_deg",
                                          "runtime_lat_lon_deg", "boundary_tag", "candidate_euler_south_east_m_s")}
                      for row in case["nodes"]],
            "elements": case["elements"], "perimeter": case["perimeter_local_ids"], "interior": case["interior_local_ids"],
            "PRE_role_ranges": {key: [min(a[key] for a in pre), max(a[key] for a in pre)] for key in
                                ("crust_thickness_m", "lab_depth_m", "surface_temperature_k", "moho_temperature_k",
                                 "lab_temperature_k", "crust_density_kg_m3", "mantle_density_kg_m3")},
            "frame": "RX_PLUS_0P5_DEG, SI. Euler transform Q(omega x r) / 31557600.",
            "node_replay_max_velocity_delta_m_s": float(np.max(abs(components-old))),
            "Euler_strain_rate": "Zero symmetric gradient on rigidly advected spherical support.",
            "contact_or_fault_count": 0, "BCs": None, "basal": None,
        },
        "source_sha256": case["source_sha256"] | {"B5_BOUNDARY_CONTRACT.json": sha(BOUNDARY)},
    }


def audit():
    parent = inventory(SHELL)
    engineering = read(SMOKE / "MANIFEST.json")
    assert engineering["regional_parent_manifest_sha256"] == parent
    assert engineering["solver_runs"] == 1
    for name in ("regional.feg", "regional_PRE.dat", "regional_smoke.exe", "MAPPED_SOLUTION.json", "native_fields.txt"):
        assert sha(SMOKE / name) == engineering["files"][name]
    current = grid_support()
    archive_sources = {name: sha(RECOVERED / name) for name in ("INPUT_READINESS.json", "REGIONAL_INPUT_TEMPLATE.json")}
    empirical = EVIDENCE / "R6_G2G3_T0_COLD_CRUST_REGIME_NEW01"
    assert not read(empirical / "AUDIT.json")["material_rock_selected"]
    return current | {
        "status": "BLOCKED_REGIONAL_CONSTITUTIVE_LOAD_AND_TRANSIENT_AUTHORITY",
        "sealed_history": archive_sources | {
            "SHELLSET_REGIONAL_MANIFEST": parent, "SHELLSET_SMOKE_MANIFEST": sha(SMOKE / "MANIFEST.json"),
            "COLD_CRUST": sha(empirical / "AUDIT.json"),
        },
        "G1": "Single-plate patch passes geometric and PRE qualification; pair 5:11 remains conditional on a specific deforming-contact model.",
        "G2": {
            "status": "BLOCKED_REGIONAL_CONSTITUTIVE_ASSIGNMENT",
            "missing": ["crust and mantle reference rock/rheology", "creep parameters and valid P/T/rate ranges",
                        "water or dry authority and effective pressure/Biot if applicable", "brittle transition/caps and uncertainty",
                        "common ShellSet LR exponent with quantified regime-dependent approximation or a separately qualified provider"],
            "alternatives": ["A source-calibrated effective common-exponent continuum on the plate-5 cut, with bounds checked against independent curves.",
                             "Distinct crust/mantle nonlinear rheologies only with a qualified native representation over the actual T/P/strain. Dry and wet curves remain scenario bounds until rock and water are assigned."],
        },
        "G3": {
            "status": "BLOCKED_LOCAL_DIFFERENTIAL_LOAD_AND_BASAL_SUPPORT",
            "missing": ["perimeter components or traction under explicit reference", "physically justified basal normal and tangential support",
                        "sole GPE owner and torque/work compatibility", "external-source validity end time"],
            "alternatives": ["Plate-5 interior response to independently sourced cut traction or differential velocity, plus a basal closure and free mechanical DOFs.",
                             "Original C028/C029 pair with explicit thin-shell fault/accommodation law or independently supported solid-contact geometry and adjoining state."],
        },
        "G4": {
            "status": "BLOCKED_ON_PHYSICAL_SOLVE_AND_STOCK_UPDATE",
            "available": "SHELLS node velocities, 7-point EDot and integrated stress map to original support. Engineering native result verified.",
            "missing": ["regional material versus open boundary policy", "physical native solution and reactions",
                        "mass/thickness law and density mode", "thermal evolution and dissipation where consumed",
                        "one accepted state advance and restart continuation"],
            "updates": {"closed_material_patch": "Advance tangential nodes with guarded geometry and conserve per-owner mass; thickness follows actual areas and qualified density.",
                        "open_cut": "Measure signed face mass, material and energy transfers and update stocks with separately validated endpoint posts."},
        },
        "first_physical_T1": None, "native_invocations": 0,
    }


if __name__ == "__main__":
    write(Path(sys.argv[1]), audit())
