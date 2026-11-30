"""Run the existing surface adapters on a static, mass-balanced SOURCE fixture."""
import importlib.metadata
import json
from pathlib import Path
import sys

import numpy as np

from arcana_worldsim.r6.fastscapelib_surface_coupling import _fastscape_basins
from arcana_worldsim.r6.gflex_flexure_adapter import (
    GFlexParameters, load_pressure_from_mass_delta, solve_gflex_1d,
)


def run(source):
    cells = source["cells"]
    area = source["exchange"]["area"]["values"]
    mass = source["exchange"]["conditional_mass"]["values"]
    height = source["exchange"]["height"]["values"]
    mask = source["exchange"]["height"]["mask"]
    owners = [row["applicability"]["owner"] for row in source["states"]]
    if mask != ["KNOWN", "KNOWN", "UNKNOWN"] or any(col[-1] is not None for col in (area, mass, height)):
        raise ValueError("SURFACE_UNKNOWN_SUPPORT")
    if not np.isclose(sum(area[:2]), source["exchange"]["area"]["source_known_integral"], rtol=1e-12):
        raise ValueError("SURFACE_AREA_CLOSURE")
    if not np.isclose(sum(mass[:2]), source["exchange"]["conditional_mass"]["source_known_integral"], rtol=1e-12):
        raise ValueError("SURFACE_MASS_CLOSURE")
    spacing = np.sqrt(np.mean(area[:2]))
    transfer = min(mass[:2]) * 1e-6
    gravity = 9.81
    pressures = load_pressure_from_mass_delta([transfer, -transfer], area[:2], gravity)
    params = GFlexParameters(spacing, 70e9, 0.25, 30000., 3300., 0., gravity)
    # Buffer nodes belong to the manufactured boundary, outside SOURCE ownership.
    flex = solve_gflex_1d([0., 0., *pressures, 0., 0.],
                          ["pad_w2", "pad_w1", *cells[:2], "pad_e1", "pad_e2"],
                          parameters=params, time_s=0.,
                          provenance={"source_parent": source["provenance_id"]})
    mass_residual = sum(p * a / gravity for p, a in zip(pressures, area[:2], strict=True)) / transfer
    if abs(mass_residual) > 1e-12 or not any(flex["deflection_m"][2:4]):
        raise ValueError("SURFACE_LOAD_OR_RESPONSE")
    # A small slope on a synthetic buffer raster tests routing only.
    raster = np.array([[height[1] - 1.] * 4,
                       [height[1] - 1., *height[:2], height[1] - 1.],
                       [height[1] - 1.] * 4])
    version = importlib.metadata.version("fastscapelib")
    basins = _fastscape_basins(raster, spacing)
    if version != "0.3.0" or np.shape(basins) != raster.shape:
        raise ValueError("FASTSCAPE_IDENTITY_OR_SHAPE")
    return dict(cells=cells, mask=mask, owners=owners, area_m2=area,
                mass_candidate_kg=mass, terrain_datum_m=height,
                loads_kg=[transfer, -transfer, None], load_relative_residual=mass_residual,
                deflection_m=[*flex["deflection_m"][2:4], None], flexure=flex,
                routing=dict(version=version, basins=basins, manufactured_raster_m=raster.tolist(),
                             discharge=None, storage=None, precipitation=None),
                source_provenance=source["provenance"],
                physical_state_updated=False, GDH1_reapplied=False)


if __name__ == "__main__":
    with Path(sys.argv[1]).open("x") as output:
        json.dump(run(json.loads(Path(sys.argv[2]).read_text())), output, indent=2, allow_nan=False)
