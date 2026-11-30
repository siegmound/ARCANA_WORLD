"""Bounded Fastscapelib routing and governed P7C checkpoint replay."""
import csv
import importlib.metadata
import json
import math
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
PIN = json.loads((HERE / "provider_contract.json").read_text())


def co2(dataset, age):
    with dataset.open(newline="") as stream:
        row, = [row for row in csv.DictReader(stream) if float(row["arcana_age_ka"]) == age]
    external = age * 1000 + 200
    lo, hi = (float(row[f"{side}_record_age_bp"]) for side in ("left", "right"))
    low, high = (float(row[f"{side}_co2_ppm"]) for side in ("left", "right"))
    if float(row["mapped_external_age_bp"]) != external or not lo <= external <= hi or lo == hi:
        raise ValueError("P7C_BRACKET")
    value = low + (external - lo) / (hi - lo) * (high - low)
    if not math.isclose(value, float(row["result_co2_ppm"]), abs_tol=1e-10, rel_tol=0):
        raise ValueError("P7C_INTERPOLATION")
    return {"co2_ppm": [value], "age_ka": age, "basis": "EXTERNAL_HISTORICAL_ANALOG",
            "external_age_bp": external, "bracket_bp": [lo, hi], "forcing_future_ARCANA": False}


def route(dataset):
    import fastscapelib as fs
    import numpy as np

    source = json.loads(dataset.read_text())
    top = source["exchange"]["height"]
    areas = source["exchange"]["area"]["values"]
    owners = [row["applicability"]["owner"] for row in source["states"]]
    if top["mask"] != ["KNOWN", "KNOWN", "UNKNOWN"] or any(
            column[-1] is not None for column in (top["values"], areas)):
        raise ValueError("D12_SUPPORT")
    rules = PIN["routing"]
    spacing = math.sqrt(sum(areas[:2]) / 2)
    shape = rules["shape"]
    z = np.full(shape, min(top["values"][:2]) - 1.)
    outlet, sink, excluded = (rules[k] for k in ("outlet", "internal_sink", "masked_source_node"))
    known = rules["known_source_nodes"]
    z.flat[known] = top["values"][:2]
    # A manufactured interior depression and one lower boundary spill point.
    z.flat[sink] -= 16
    z.flat[outlet] -= 8
    blocked = np.zeros(shape, bool)
    blocked.flat[excluded] = True
    grid = fs.RasterGrid(shape, [spacing, spacing], [fs.NodeStatus.CORE] * 4)

    def paths(operations):
        graph = fs.FlowGraph(grid, operations)
        graph.base_levels = [outlet]
        graph.mask = blocked
        filled = np.asarray(graph.update_routes(z.copy()))
        receiver = graph.impl().receivers[:, 0]
        rows = {}
        for node in range(z.size):
            if node == excluded:
                continue
            current, seen = node, []
            while current not in seen and current != excluded:
                seen.append(current)
                target = int(receiver[current])
                if current == target:
                    break
                current = target
            else:
                raise ValueError("ROUTING_CYCLE_OR_MASK")
            rows[node] = seen
        return filled, rows

    _, initial = paths([fs.SingleFlowRouter()])
    modified, resolved = paths([fs.PFloodSinkResolver(), fs.SingleFlowRouter()])
    if initial[sink] != [sink] or resolved[sink][-1] != outlet or any(
            path[-1] != outlet for path in resolved.values()):
        raise ValueError("ROUTING_OUTLET_OR_DEPRESSION")
    if modified.flat[sink] <= z.flat[sink] or modified.flat[outlet] != z.flat[outlet]:
        raise ValueError("ROUTING_BAD_FILL")
    if any(np.any(np.diff(modified.ravel()[path]) > 0) for path in resolved.values()):
        raise ValueError("ROUTING_UPHILL")
    return dict(version=importlib.metadata.version("fastscapelib"), shape=shape, spacing_m=spacing,
                cells=source["cells"], owner=owners, source_mask=top["mask"],
                outlet_nodes=[outlet], next_raster_node=[resolved[node][1] for node in known] + [None],
                basin_outlet_node=[outlet, outlet, None], initial_paths=initial, resolved_paths=resolved,
                excluded_raster_node=excluded, sink_fill_m=float(modified.flat[sink] - z.flat[sink]),
                elevation_edited_in_parent=False, precipitation=None, discharge=None, infiltration=None,
                evaporation=None, storage=None)


if __name__ == "__main__":
    out, mode, dataset, *args = sys.argv[1:]
    result = route(Path(dataset)) if mode == "route" else co2(Path(dataset), float(args[0]))
    with Path(out).open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
