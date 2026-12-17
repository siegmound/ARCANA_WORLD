"""Measure coastal ownership error at higher Gaussian resolution on the same SOURCE."""
from math import pi
from pathlib import Path
import sys

import numpy as np
from scipy import sparse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r30"))
import geography as g
from identity import REPO, read, sha, write

R30 = REPO.parent / "ARCANA_R6_T0_R30_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R30_20261212_NEW01"
R31 = REPO.parent / "ARCANA_R6_T0_R31_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R31_20261212_NEW01"


def ownership(areas, radius):
    land, wet = areas.T
    mixed = (land > 0) & (wet > 0)
    return {
        "mixed_cells": int(mixed.sum()),
        "area_minority_m2": float(np.minimum(land, wet).sum() * radius**2),
        "planet_fraction_minority": float(np.minimum(land, wet).sum() / (4*pi)),
        "pure_land_cells": int(np.count_nonzero((land > 0) & (wet == 0))),
        "pure_ocean_cells": int(np.count_nonzero((wet > 0) & (land == 0))),
        "pure_land_area_m2": float(land[~mixed].sum() * radius**2),
        "pure_ocean_area_m2": float(wet[~mixed].sum() * radius**2),
        "excluded_mixed_support_land_m2": float(land[mixed].sum() * radius**2),
        "excluded_mixed_support_ocean_m2": float(wet[mixed].sum() * radius**2),
    }


def audit(out, previous=None):
    parent = read(R31 / "climate.json")
    coast = parent["fractional_SOURCE_support"]
    traced = REPO.parent / "ARCANA_R6_T0_R29_DELIVERY_NEW01/work/exo_build_corrected/control"
    for name in ("surfmod.f90", "landmod.f90", "seamod.f90"):
        assert sha(traced / name) == parent["native_reused_sources"][name]
    assert "mpsurfgp('dls' ,dls ,NHOR,1)" in (traced / "surfmod.f90").read_text()
    assert "make sure, that land sea mask values are 0 or 1" in (traced / "landmod.f90").read_text()
    assert "where(dls(:) < 0.5)" in (traced / "seamod.f90").read_text()

    low_map = R30 / "source_mapping.npz"
    assert sha(low_map) == coast["R30_sha256"]
    low = np.load(low_map)["land_wet_angle"]
    mesh, data, authority = g.sources()
    ids = data["triangle_node_id"]
    assert np.array_equal(ids, mesh["triangle_node_id"])
    pos = np.searchsorted(mesh["node_id"], ids)
    assert np.array_equal(mesh["node_id"][pos], ids)
    vertices = mesh["unit_xyz"][pos]
    angles = data["solid_angle_sr"]
    land, wet = data["land"], data["ocean_elevation_known"]
    assert (land ^ wet).all()
    radius = authority["radius_m"]
    g.N_LAT, g.N_LON, g.DLON = 64, 128, 2*pi/128
    _, weights = np.polynomial.legendre.leggauss(g.N_LAT)
    edges = np.r_[-1, -1 + np.cumsum(weights)]
    edges[-1] = 1.
    cell_angle = np.repeat(weights*g.DLON, g.N_LON)
    panels = (64, 128) if previous is None else (128, 256)
    if previous is None:
        first, _ = g.intersections(vertices, angles, edges, panels[0])
    else:
        earlier = read(previous / "coastal.json")
        raw = previous / "coastal_support.npz"
        assert sha(raw) == earlier["coastal_support_sha256"]
        with np.load(raw) as archived:
            assert np.array_equal(archived["sin_lat_edges"], edges)
            first = sparse.csr_matrix((archived["weights"], archived["triangles"], archived["pointers"]),
                                      shape=(g.N_LAT*g.N_LON, len(angles)))
    fine, normalization = g.intersections(vertices, angles, edges, panels[1])
    high = np.column_stack((fine@land.astype(float), fine@wet.astype(float)))
    assert np.max(abs(np.asarray(fine.sum(axis=0)).ravel()-angles)) < 1e-16
    row_error = float(np.max(abs(high.sum(axis=1)-cell_angle)/cell_angle))
    delta = float(np.max(np.asarray(abs(fine-first).sum(axis=1)).ravel()/cell_angle))
    owner_error = abs(high.sum(axis=0)-[angles[land].sum(), angles[wet].sum()])
    assert float(max(owner_error)) < 1e-12
    np.savez_compressed(out / "coastal_support.npz", land_wet_angle=high, cell_angle=cell_angle,
                        weights=fine.data, triangles=fine.indices, pointers=fine.indptr, sin_lat_edges=edges)
    baseline, candidate = [ownership(a, radius) for a in (low, high)]
    assert baseline["mixed_cells"] == 190
    assert np.isclose(baseline["area_minority_m2"], coast["minimum_getting_wrong_owner_under_any_binary_mask_m2"])
    return {
        "status": "BLOCKED_NATIVE_FRACTIONAL_ENDPOINT_AND_VERTICAL_IMPORT",
        "native_fractional": "Fractional input can be read but land initialization thresholds it and sea uses the same binary decision. The exact R31 runnable branch supplies no separate land and sea state for one mixed cell.",
        "R31_T21_32x64": baseline, "higher_gaussian_64x128": candidate | {
            "status": "PASS_STATIC_MAPPING" if max(row_error, delta) <= 1e-5 else "PARTIAL_TARGET_AREA_CONVERGENCE",
            "source_triangles": len(angles), "max_target_relative_area_defect": row_error,
            "arc_subdivision_comparison": list(panels), "arc_subdivision_row_delta": delta, "pre_normalization_triangle_defect": normalization,
            "endpoint_ownership_authority": "Static SOURCE geometry only, not a built native T42 model.",
        },
        "restricted_domains": "Publish quantitative pure-cell support. The pinned runtime couples globally through spectral dynamics. Masking only the reported cells cannot close a regional or global initialized atmospheric inventory.",
        "minimum_adapter": "Retain co-located land and water surface states, weight applied water/energy exchanges by measured support and bind thermodynamic stocks, filter terms and vertical import against independent observations before a native run.",
        "R31_5772K_reference": parent["ratified_spectral_reference"], "native_geographic_invocations": 0,
        "distinct_R31_witnesses": [row["witness"] for row in parent["conditional_witnesses"]],
        "coastal_support_sha256": sha(out / "coastal_support.npz"),
        "prior_partial_report_sha256": None if previous is None else sha(previous / "coastal.json"),
    }


if __name__ == "__main__":
    output = Path(sys.argv[1])
    previous = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    write(output / "coastal.json", audit(output, previous))
