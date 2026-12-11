"""Qualify instrumentation parity before attributing the archived split discrepancy."""
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r21"))
from exo_audit import compare, restart, scalar
from exo_trace_build import SPECTRAL, GRID, UPDATES

TELEMETRY = re.compile(r"^\* (?:User +time|System time|Total CPU time|Memory usage|Page reclaims|"
                       r"Disk read|Disk write|Seconds per sim year|Minutes per sim year|Sim years per day)\b")


def checksum(raw):
    return hashlib.sha256(raw).hexdigest()


def telemetry_free(path):
    return [line for line in path.read_text().splitlines() if not TELEMETRY.match(line)]


def equivalence(control, traced):
    expected = {p.name for p in control.iterdir() if p.is_file()}
    actual = {p.name for p in traced.iterdir() if p.is_file() and not p.name.startswith("r26_")}
    if expected != actual:
        raise ValueError("Instrumentation changed the scientific output inventory")
    records = {}
    for name in sorted(expected):
        a, b = control / name, traced / name
        records[name] = (telemetry_free(a) == telemetry_free(b) if name == "plasim_diag"
                         else a.read_bytes() == b.read_bytes())
    return records


def traces(path):
    raw = path.read_bytes()
    offset = 0

    def unpack(fmt):
        nonlocal offset
        values = struct.unpack_from(fmt, raw, offset)
        offset += struct.calcsize(fmt)
        return values

    def data(size):
        nonlocal offset
        part = raw[offset:offset + size]
        if len(part) != size:
            raise ValueError("Truncated trace")
        offset += size
        return part

    results = {}
    while offset < len(raw):
        phase, *counters, seed_len = unpack("<32s14i")
        clock = counters[0]
        phase = phase.decode().strip()
        key = (clock, phase)
        if key in results or not 1 <= seed_len <= 128:
            raise ValueError(f"Bad trace phase {key}")
        rng = data(4 * seed_len)
        fields = {}
        for expected in (*SPECTRAL, *GRID, *UPDATES):
            name, width, rank = unpack("<32s2i")
            dims = unpack(f"<{rank}i")
            if name.decode().strip() != expected or width != 8 or rank not in (1, 2):
                raise ValueError(f"Trace kind/name/shape changed for {expected}")
            fields[expected] = (dims, data(width * int(np.prod(dims))))
        results[key] = {"counters": counters, "rng": rng, "fields": fields}
    return results


def record_io(path, serialized):
    raw = path.read_bytes()
    offset = 0
    count, missing, keys = 0, [], set()
    while offset < len(raw):
        key, kind, n0, n1, width = struct.unpack_from("<16s4i", raw, offset)
        key = key.decode().strip()
        offset += 32
        size = n0 * n1 * width
        if n0 < 1 or n1 < 1 or (kind, width) not in ((1, 4), (2, 8)) or offset + size > len(raw):
            raise ValueError("Malformed native restart trace record")
        if raw[offset:offset + size] != serialized[key]:
            missing.append(key)
        offset += size
        count += 1
        keys.add(key)
    return {"record_observations": count, "unique_names": len(keys),
            "unobserved_serialized_names": sorted(set(serialized) - keys),
            "mismatched_names": missing}


def difference(a, b):
    x, y = np.frombuffer(a, dtype="<f8"), np.frombuffer(b, dtype="<f8")
    if len(x) != len(y):
        raise ValueError("Trace shapes differ")
    return {"exact": a == b, "a_sha256": checksum(a), "b_sha256": checksum(b),
            "max_abs": np.max(abs(x - y)).item(),
            "rel_l2": float(np.linalg.norm(x - y) / max(np.linalg.norm(x), 1e-14))}


def audit(work):
    names = ("continuous", "resumed")
    models = {arm: {kind: work / f"exo_{arm}_{kind}/model" for kind in ("control", "traced")}
              for arm in names}
    report = {"scope": "External T21/L10 diagnostic only", "historical_segmented": "FAIL",
              "threshold": 1e-10, "annual_scientific_equivalence": "UNQUALIFIED",
              "whole_system_budgets": "UNBOUNDED", "original_split_pre_write_memory": "UNOBSERVED",
              "build": json.loads((work / "exo_build/build_identity.json").read_text())}
    parity = {arm: equivalence(models[arm]["control"], models[arm]["traced"]) for arm in names}
    report["control_equivalence_by_file"] = parity
    report["control_equivalence"] = "PASS" if all(all(r.values()) for r in parity.values()) else "FAIL"
    if report["control_equivalence"] == "FAIL":
        return report | {"attribution": "BLOCKED_INSTRUMENTATION_INEQUIVALENCE"}

    phase = {}
    checkpoints = {}
    io_checks = {}
    for arm in names:
        model = models[arm]["traced"]
        endpoint = restart(model / "plasim_status")
        initial = restart(model / "plasim_restart")
        if (scalar(initial, "nstep"), scalar(endpoint, "nstep")) != (
                (23040 if arm == "continuous" else 23200), 23201):
            raise ValueError("Native clocks do not match R26 protocol")
        io_checks[arm] = {"read": record_io(model / "r26_reads.bin", initial),
                          "write": record_io(model / "r26_writes.bin", endpoint)}
        if any(result["mismatched_names"] for result in io_checks[arm].values()):
            raise ValueError("Native restart record trace differs from its serialized counterpart")
        phase[arm] = traces(model / "r26_trace.bin")
        checkpoints[arm] = endpoint
    head = (23200, "pre_adiabatic")
    pairs = {}
    key_fields = (*SPECTRAL, "ysst", "xicec", "xiced", "xsnow")
    order = ("pre_adiabatic", "after_adiabatic", "pre_first_physics_tendency", "after_diabatic",
             "before_spectral_filter", "after_spectral_filter", "after_accumulator")
    for marker in order:
        clock = (23200, marker)
        a, b = (phase[arm][clock] for arm in names)
        fields = key_fields if clock == head else (*key_fields, *GRID[:9], *UPDATES)
        result = {}
        for name in fields:
            (shape_a, x), (shape_b, y) = a["fields"][name], b["fields"][name]
            if shape_a != shape_b:
                raise ValueError("Native phase shape mismatch")
            result[name] = {"shape_Fortran_order": shape_a} | difference(x, y)
        pairs[marker] = {"fields": result, "rng_equal": a["rng"] == b["rng"],
                         "continuous_counters": a["counters"], "resumed_counters": b["counters"]}
    meaningful = {name: [k for k, v in record["fields"].items() if v["rel_l2"] > 1e-10]
                  for name, record in pairs.items()}
    split = restart(models["resumed"]["traced"] / "plasim_restart")
    unbroken = phase["continuous"][head]
    read = phase["resumed"][(23200, "after_atmos_read")]
    checkpoint_comparison = {}
    for field in key_fields:
        if field in split:
            _, live = unbroken["fields"][field]
            if len(live) == len(split[field]):
                checkpoint_comparison[field] = difference(live, split[field])
    after_read = {
        field: read["fields"][field][1] == split[field]
        for field in SPECTRAL if field in split and len(read["fields"][field][1]) == len(split[field])
    }
    marker = next((name for name in order if meaningful[name]), None)
    initializers = ("after_atmos_read", "after_miscini", "after_fluxini", "after_radini",
                    "after_carbonini", "after_rainini", "after_surfini")
    observed_initializers = {}
    for name in initializers:
        stage = phase["resumed"][(23200, name)]
        spectra = stage["fields"]
        observed_initializers[name] = {
            "spm_vs_read": difference(read["fields"]["spm"][1], spectra["spm"][1]),
            "spm_equals_current_sp": spectra["spm"][1] == spectra["sp"][1],
            "current_sp_exactly_retained": read["fields"]["sp"][1] == spectra["sp"][1],
            "rng_equal_to_read": read["rng"] == stage["rng"],
        }
    first_init_change = next((name for name, row in observed_initializers.items()
                              if not row["spm_vs_read"]["exact"]), None)
    if (marker == "pre_adiabatic" and meaningful[marker] == ["spm"]
            and all(row["exact"] for row in checkpoint_comparison.values())
            and all(after_read.values()) and first_init_change == "after_surfini"
            and observed_initializers[first_init_change]["spm_equals_current_sp"]
            and observed_initializers[first_init_change]["current_sp_exactly_retained"]):
        classification = "INITIALIZATION_SURFINI_REPLACES_PRESSURE_MEMORY"
    else:
        classification = "UNRESOLVED_FIRST_WRITER_NOT_PROVEN"
    base = HERE.parents[1].parent / "ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1R20_20261130_NEW01"
    src = base / "private_runtime/exoplasim-3.4.2/exoplasim/plasim/bld"
    names_and_pins = {
        "surfmod.f90": "910eca66e55db52a5d8b5acef8baaba5198ee64c3d3a3a6d50047ddd0a0f924e",
        "glaciermod.f90": "39421da92363969159a3bdf5800d57b771a1ca753f56e59368bba744d5a620be",
    }
    if any(checksum((src / name).read_bytes()) != a_sha for name, a_sha in names_and_pins.items()):
        raise ValueError("Initializer source drift")
    diag = (models["resumed"]["traced"] / "plasim_diag").read_text()
    if not (re.search(r"(?m)^ NGLACIER=0\s*,", diag) and "New Topography after glaciers" in diag):
        raise ValueError("Glacier initializer branch was not observed")
    return report | {
        "attribution": classification, "first_comparable_phase_over_gate": marker,
        "first_comparable_fields_over_gate": meaningful.get(marker, []),
        "resumed_initializer_trace": observed_initializers,
        "first_resumed_initializer_change": first_init_change,
        "source_crosscheck": {"source_sha256": names_and_pins,
                              "causal_chain": ["surfmod.f90:448", "glaciermod.f90:212",
                                               "glaciermod.f90:268", "mpimod_stub.f90:mpscsp"],
                              "exact_inside_glacierini_tap": False},
        "raw_restart_io": io_checks, "continuous_23200_vs_serialized_split_records": checkpoint_comparison,
        "resumed_atmosphere_post_read_vs_staged_records": after_read,
        "phase_pairs": pairs, "counter_order": ["nstep", "nhcstp", "nstep1", "mstep", "naccuout", "nrestart",
                                              "ndatim[1:7]"],
        "phase_inventory": {arm: [list(k) for k in phase[arm]] for arm in names},
        "final_segmented_comparison": compare(checkpoints["continuous"], checkpoints["resumed"], 1e-10, 1e-14),
    }


if __name__ == "__main__":
    root, output = map(Path, sys.argv[1:])
    report = audit(root)
    with output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
