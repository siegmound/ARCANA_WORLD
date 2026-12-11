"""Audit R27 corrected split writer bytes and first matched divergence."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r26"))
from exo_compare import SPECTRAL, difference, equivalence, record_io, restart, scalar, traces
sys.path.insert(0, str(HERE.parent / "r6_t0_r21"))
from exo_audit import compare


def audit(work):
    arms = ("continuous", "split", "resumed")
    models = {arm: {variant: work / f"exo_{arm}_{variant}/model" for variant in ("control", "traced")}
              for arm in arms}
    verdicts = {arm: equivalence(models[arm]["control"], models[arm]["traced"]) for arm in arms}
    data = {"per_file_equivalence": verdicts,
            "original_R26_preserved": {"instrumentation": "PASS", "segmented": "FAIL"},
            "run_count": 6, "annual_scientific_equivalence": "UNQUALIFIED", "budgets": "UNBOUNDED",
            "build": json.loads((work / "exo_build/build_identity.json").read_text())}
    if not all(all(v.values()) for v in verdicts.values()):
        return data | {"instrumentation": "FAIL", "attribution": "BLOCKED_INSTRUMENTATION_INEQUIVALENCE"}
    endpoints = {a: restart(models[a]["traced"] / "plasim_status") for a in arms}
    starts = {a: restart(models[a]["traced"] / "plasim_restart") for a in arms}
    clocks = {a: [scalar(starts[a], "nstep"), scalar(endpoints[a], "nstep")] for a in arms}
    if clocks != {"continuous": [23040, 23201], "split": [23040, 23200], "resumed": [23200, 23201]}:
        raise ValueError("Incorrect matched arm clocks")
    io = {a: {"read": record_io(models[a]["traced"] / "r26_reads.bin", starts[a]),
              "write": record_io(models[a]["traced"] / "r26_writes.bin", endpoints[a])} for a in arms}
    if any(v["mismatched_names"] for arm in io.values() for v in arm.values()):
        raise ValueError("Read data do not match the serialized medium")
    if (models["split"]["traced"] / "plasim_status").read_bytes() != (
            models["resumed"]["traced"] / "plasim_restart").read_bytes():
        raise ValueError("Corrected split checkpoint lineage changed")
    observations = {a: traces(models[a]["traced"] / "r26_trace.bin") for a in arms}
    split_state = observations["split"][(23200, "before_restart_writer")]
    ongoing = observations["continuous"][(23200, "pre_adiabatic")]
    phases = observations["resumed"]
    keys = (*SPECTRAL, "ysst", "xicec", "xiced", "xsnow")

    def diff(a, b, names):
        out = {}
        for k in names:
            shape, x = a["fields"][k]
            shape_b, y = b["fields"][k]
            if shape != shape_b:
                raise ValueError("Incompatible phase shape")
            out[k] = {"shape_Fortran_order": shape} | difference(x, y)
        return out

    phase_list = ("pre_adiabatic", "after_adiabatic", "pre_first_physics_tendency",
                  "after_diabatic", "before_spectral_filter", "after_spectral_filter", "after_accumulator")
    stages = {}
    for tag in phase_list:
        a, b = [observations[arm][(23200, tag)] for arm in ("continuous", "resumed")]
        fields = keys if tag == "pre_adiabatic" else (*keys, "dp", "dq", "dt", "spp", "sqp", "stp", "sdp", "szp")
        stages[tag] = {"fields": diff(a, b, fields), "rng_equal": a["rng"] == b["rng"],
                       "continuous_counters": a["counters"], "resumed_counters": b["counters"]}
    first = next((name for name, row in stages.items() if not row["rng_equal"] or any(
                  x["rel_l2"] > 1e-10 for x in row["fields"].values())), None)
    writer = {k: difference(split_state["fields"][k][1], endpoints["split"][k])
              for k in keys if k in endpoints["split"]}
    pressure_memory = {
        tag: difference(endpoints["split"]["spm"], phases[(23200, tag)]["fields"]["spm"][1])
        for tag in ("after_atmos_read", "after_rainini", "after_surfini", "pre_adiabatic")}
    parity = compare(endpoints["continuous"], endpoints["resumed"], 1e-10, 1e-14)
    affected = [k for k, v in parity.items() if not v["pass"]]
    return data | {
        "instrumentation": "PASS", "clock": clocks, "restart_record_evidence": io,
        "corrected_writer_memory_vs_serialized": writer, "corrected_uninterrupted_vs_split_writer": diff(ongoing, split_state, keys),
        "corrected_pressure_memory": pressure_memory, "segmented": "FAIL" if affected else "PASS_SHORT_WINDOW_ONLY",
        "first_remaining_matched_phase": first,
        "first_remaining_fields": [] if first is None else [k for k, v in stages[first]["fields"].items() if v["rel_l2"] > 1e-10],
        "phase_records": stages, "end_state_full_record_comparison": parity,
        "failed_end_state_records": affected, "original_split_writer_memory": "UNOBSERVED",
        "original_additional_invocations": 0, "source_patch_iterations": 1,
    }


if __name__ == "__main__":
    work, target = map(Path, sys.argv[1:])
    report = audit(work)
    with target.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
