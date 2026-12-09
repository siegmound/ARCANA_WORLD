"""Conservative first-order SOURCE parent-cell remap, for input sensitivity only."""
import json
from pathlib import Path
import sys

import numpy as np
from arcana_worldsim.r6.initial_world.grid import GlobalGrid1Degree
from reconcile import digest, load, sealed

R11 = load(Path(__file__).resolve().parents[1] / "r6_t0_r12/contract.json")["R11_manifest"]

def overlap(dst, src):
    return np.maximum(0., np.minimum(dst[1:, None], src[None, 1:]) -
                      np.maximum(dst[:-1, None], src[None, :-1]))

def main(r11, output):
    path = sealed(r11, "geography/triangle_ledger.npz", R11)
    grid = GlobalGrid1Degree()
    source_lat = np.sin(np.deg2rad(grid.lat_bounds_deg))
    source_lon = np.deg2rad(grid.lon_bounds_deg)
    source_area = grid.radius_m**2 * np.diff(source_lat)[:, None] * np.diff(source_lon)
    with np.load(path, allow_pickle=False) as ledger:
        ids = np.array([int(key[7:10]) * grid.nlon + int(key[12:15]) for key in ledger["parent_cell"]])
        area = ledger["solid_angle_sr"] * grid.radius_m**2
        land = ledger["land"]
        wet_known = ~land & ledger["ocean_elevation_known"]
        wet_unknown = ~land & ~ledger["ocean_elevation_known"]
        je = ledger["rock_top_elevation_m"]
        eligible = land | wet_known
        if not np.all(np.isfinite(je[eligible])):
            raise ValueError("Nonfinite elevation on eligible SOURCE support")
        def collect(weights):
            return np.bincount(ids, weights=weights, minlength=grid.cell_count).reshape(grid.shape)
        columns = {"total_area_m2": collect(area), "land_area_m2": collect(area * land),
                   "known_wet_area_m2": collect(area * wet_known), "unknown_wet_area_m2": collect(area * wet_unknown),
                   "D12_area_m2": collect(area * ledger["PRE_D12"]),
                   "land_elevation_area_m3": collect(area * np.where(land, je, 0.)),
                   "known_bathymetry_area_m3": collect(area * np.where(wet_known, je, 0.))}
    rows = {}
    for name, nlat, nlon in (("T21", 32, 64), ("T42", 64, 128)):
        nodes, weights = np.polynomial.legendre.leggauss(nlat)
        target_lat = np.r_[-1., -1. + np.cumsum(weights)]
        target_lat[-1] = 1.
        # Native lon centers start at 0. Split the sector centered on 180° at the seam.
        width = 2*np.pi/nlon
        lon_edges = np.r_[-np.pi, -np.pi + width*(np.arange(nlon) + .5), np.pi]
        wy, wx = overlap(target_lat, source_lat), overlap(lon_edges, source_lon)
        fields = {}
        errors = {}
        for field, column in columns.items():
            dest = grid.radius_m**2 * (wy @ (column/source_area) @ wx.T)
            dest[:, 0] += dest[:, -1]
            dest = np.roll(dest[:, :-1], nlon//2, axis=1)
            errors[field] = float(abs(dest.sum() - column.sum()) / max(1., abs(column).sum()))
            fields[field] = dest
        if max(errors.values()) > 1e-12:
            raise ValueError(f"{name} extensive remap conservation failure")
        land_area, wet_area = fields["land_area_m2"], fields["known_wet_area_m2"]
        wet_unknown_area = fields["unknown_wet_area_m2"]
        fields["land_mean_elevation_m"] = np.divide(fields["land_elevation_area_m3"], land_area,
                    out=np.full_like(land_area, np.nan), where=land_area > 0)
        fields["wet_mean_rock_elevation_m"] = np.divide(fields["known_bathymetry_area_m3"], wet_area,
                    out=np.full_like(wet_area, np.nan), where=wet_area > 0)
        mixed = (land_area > 0.) & ((wet_area + wet_unknown_area) > 0.)
        rows[name] = {"shape": [nlat, nlon], "relative_extensive_errors": errors,
                      "totals": {field: float(fields[field].sum()) for field in columns},
                      "mixed_land_wet_cells": int(mixed.sum()),
                      "mixed_cell_area_m2": float(fields["total_area_m2"][mixed].sum()),
                      "cells_with_unresolved_wet_area": int((wet_unknown_area > 0.).sum()),
                      "max_parent_support_area_bias_m2": float(np.max(abs(columns["total_area_m2"] - source_area)))}
        np.savez_compressed(output / f"{name}.npz", latitude_deg=np.rad2deg(np.arcsin(nodes)),
                            longitude_deg=np.arange(nlon)*360./nlon, **fields)
    (output / "remap.json").write_text(json.dumps({"SOURCE_sha256": digest(path), "rows": rows,
        "method": "R11 triangles aggregated by SOURCE parent; overlap uniform within parent in sin(latitude) and longitude; Gaussian edges from quadrature weights",
        "scope": "Conditional geometry and extensive first moment. Does not resolve coastline subcell placements or turn unknown values into physical forcing."}, indent=2) + "\n")

if __name__ == "__main__":
    main(*(Path(value).resolve() for value in sys.argv[1:]))
