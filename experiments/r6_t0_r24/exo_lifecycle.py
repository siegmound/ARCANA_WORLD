"""Read sealed checkpoint custody and locate planned matched native probe hooks."""
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r21"))
from exo_audit import compare, restart, scalar
sys.path.insert(0, str(HERE.parent / "r6_t0_r12"))
from gravity import sealed

R23 = json.loads((HERE.parent / "r6_t0_r23/receipt.json").read_text())
PHASES = {
    "before_serialization": ["call restart_prepare(plasim_status)"],
    "after_checkpoint_read": ["call read_atmos_restart"],
    "after_initializers": ["call miscini", "call fluxini", "call radini", "call carbonini", "call rainini", "call surfini"],
    "before_first_tendency": ["call gridpointa"],
    "after_candidate_and_filter": ["call spectrala", "call gridpointd", "call spectrald"],
    "accumulator_events": ["call outaccu", "call outreset", "nhcstp = nhcstp + 1"],
}
COMPARE = json.loads((HERE.parent / "r6_t0_r21/exo_contract.json").read_text())["comparison"]


def audit(r21, r22, fair, build):
    def parent(root, round_, path):
        return sealed(root, path, R23["parents"][round_]["manifest_sha256"])

    original = parent(r21, "21", "exo_continue/split_a/model/plasim_status")
    models = {case: f"exo_probe/{case}/model/" for case in ("continuation_161", "resumed_1")}
    staged = parent(r22, "22", models["resumed_1"] + "plasim_restart")
    if original.read_bytes() != staged.read_bytes():
        raise ValueError("Resume staging changed serialized bytes")
    inputs = {k: restart(parent(r22, "22", v + "plasim_restart")) for k, v in models.items()}
    ends = {k: restart(parent(r22, "22", v + "plasim_status")) for k, v in models.items()}
    clocks = {k: [scalar(inputs[k], "nstep"), scalar(ends[k], "nstep")] for k in models}
    if clocks != {"continuation_161": [23040, 23201], "resumed_1": [23200, 23201]}:
        raise ValueError("Unexpected native clock boundary")
    a, b = [parent(r22, "22", v + "plasim_namelist").read_text() for v in models.values()]
    strip_steps = lambda s: re.sub(r"^\s*N_RUN_STEPS\s*=.*$", "", s, flags=re.MULTILINE)
    if strip_steps(a) != strip_steps(b):
        raise ValueError("Unexpected independent namelist change")
    # The other module namelists must match as well.
    manifest = json.loads((r22 / "MANIFEST.json").read_text())["files"]
    parameters = {p.removeprefix(models["continuation_161"]): digest
                  for p, digest in manifest.items()
                  if p.startswith(models["continuation_161"]) and p.endswith("_namelist") and not p.endswith("/plasim_namelist")}
    for name in parameters:
        if parent(r22, "22", models["continuation_161"] + name).read_bytes() != parent(r22, "22", models["resumed_1"] + name).read_bytes():
            raise ValueError(f"Different module namelist: {name}")
    file = build / "plasim.f90"
    pin = json.loads((fair / "upstream_source_hashes.json").read_text())["exoplasim"]["plasim/bld/plasim.f90"]
    sha = hashlib.sha256(file.read_bytes()).hexdigest()
    if sha != pin:
        raise ValueError("ExoPlaSim source drift")
    lines = file.read_text().lower().splitlines()
    hooks = {phase: {label: [i for i, line in enumerate(lines, 1) if line.lstrip().startswith(label)]
                     for label in labels} for phase, labels in PHASES.items()}
    if not all(indices for phase in hooks.values() for indices in phase.values()):
        raise ValueError("Expected instrumentation hook missing")
    compared = compare(*ends.values(), COMPARE["max_prognostic_relative_l2"], COMPARE["absolute_floor"])
    return {
        "r22_clock_boundaries": clocks, "continued_checkpoint_record_count": len(inputs["resumed_1"]),
        "serialized_split_staging_byte_identical": True,
        "module_namelists_match": len(parameters),
        "plasim_namelist_only_N_RUN_STEPS_differs": True,
        "source_sha256": sha, "source_file": "plasim/bld/plasim.f90", "phase_hooks": hooks,
        "retained_record_comparison": {k: compared[k] for k in ("sp", "sq", "spm", "sqm", "seed", "ysst", "xicec")},
        "archived_in_memory_phase_pairs": 0,
        "native_phase_attribution": "BLOCKED_NO_MATCHED_PHASE_DUMPS_OR_AUTHORIZED_RESTART",
        "scientific_equivalence": "FAIL_HISTORICAL_SEGMENTED",
        "annual_operation": "DOCUMENTED; SCIENTIFIC_EQUIVALENCE_UNQUALIFIED",
        "complete_budgets": "UNBOUNDED", "native_runs": 0,
    }


if __name__ == "__main__":
    r21, r22, fair, build, target = map(Path, sys.argv[1:])
    result = audit(r21, r22, fair, build)
    with target.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")
