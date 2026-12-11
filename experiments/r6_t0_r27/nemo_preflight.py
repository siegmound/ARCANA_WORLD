"""Freeze Contract A source semantics and independent binary64 gate before launch."""
import json
from pathlib import Path
import re
import sys

from nemo_column import ARMS, RHO0, digest


def audit(work):
    cfg = work / "nemo_config_recovery"
    build = work / "nemo_build"
    identity = json.loads((build / "identity.json").read_text())
    model = build / identity["binary"]
    if digest(model) != identity["binary_sha256"]:
        raise ValueError("NEMO build digest drift")
    key_file = build / "nemo/tests/R27A/cpp_R27A.fcm"
    if "key_linssh" in key_file.read_text().split():
        raise ValueError("Linear free surface compile key still active")
    roots = build / "nemo/tests/R27A/MY_SRC"
    compiled = [roots / k for k in identity["configuration_source_sha256"]]
    if any(digest(path) != identity["configuration_source_sha256"][path.name] for path in compiled):
        raise ValueError("NEMO source drift")
    actual_cfg = (cfg / "namelist_cfg").read_text()
    actual_ref = (cfg / "namelist_ref").read_text()

    def effective(key):
        pattern = rf"(?mi)^\s*{key}\s*=\s*([^ !\n/]+)"
        result = re.findall(pattern, actual_cfg) or re.findall(pattern, actual_ref)
        if len(result) != 1:
            raise ValueError(f"Unbound namelist value {key}")
        return result[0].rstrip(",").casefold()

    settings = {k: effective(k) for k in ("ln_linssh", "ln_teos10", "ln_eos80", "ln_glo_trd",
      "nn_fsbc", "rn_Dt", "ln_usr", "nn_fwb", "nn_ice", "ln_rnf", "ln_ssr", "ln_bdy",
      "ln_dynspg_exp", "ln_dynspg_ts", "ln_1st_euler", "ln_hpg_sco", "ln_hpg_zco", "ln_zdfiwm")}
    expect = (".false.", ".true.", ".false.", ".false.", "1", "60.", ".true.",
              "0", "0", ".false.", ".false.", ".false.", ".true.", ".false.", ".true.", ".true.", ".false.", ".false.")
    if tuple(settings.values()) != expect:
        raise ValueError("Contract A configuration mismatch")
    v0, s0, area, dt = 375., 34., 25., 60.
    epsilon = 2 ** -53
    gamma = 1024 * epsilon / (1 - 1024 * epsilon)
    # Nested conservative additions on this one-column, two-step support.
    # This rounds up both initial and final storage and the source term.
    bound = {"volume_m3": gamma * 2 * (v0 + 1), "tracer_g_kg_m3": gamma * 2 * ((v0 + 1) * (s0 + 1))}
    if not (bound["volume_m3"] < 1e-8 and bound["tracer_g_kg_m3"] < 1e-7):
        raise ValueError("Historical gates below conservative roundoff bound")
    expected = {}
    for arm, (flux, fraction) in ARMS.items():
        total = flux * area * dt
        expected[arm] = {"solution_kg": total, "solvent_kg": total * (1 - fraction),
                         "solute_kg": total * fraction, "volume_m3": total / RHO0,
                         "tracer_g_kg_m3": 1000 * total * fraction / RHO0}
    return {"verdict": "PASS_R27_CONTRACT_A_PRE_RUN_ONLY", "namelists_sha256": {
          name: digest(cfg / name) for name in ("namelist_cfg", "namelist_ref", "iodef.xml")},
        "native_build_sha256": identity["binary_sha256"], "expected": expected,
        "roundoff_bound": bound, "gates": {"volume_m3": 1e-8, "tracer_g_kg_m3": 1e-7},
        "effective_settings": settings, "reference_density_kg_m3": RHO0,
        "native_mapping": "emp=-total solution mass flux; sfx=1000×actual solute flux in g m^-2 s^-1; volume and tracer update divide by rho0.",
        "predeclared_phases": "Euler input, candidate before filter, committed time levels after swap, one later accepted phase. Validate actual samples and time weights.",
        "scope": "Native volume and reference-composition tracer; physical mass representation is separate."}


if __name__ == "__main__":
    w, out = map(Path, sys.argv[1:])
    report = audit(w)
    with out.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
