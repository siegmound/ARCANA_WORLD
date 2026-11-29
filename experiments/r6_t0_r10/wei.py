"""Adjudicate phase-specific calorimetry independently of the R9 result."""
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

from numpy.polynomial import Polynomial

HERE = Path(__file__).resolve().parent
PIN = json.loads((HERE / "wei_pin.json").read_text())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fit(coefficients, x):
    return x * (1 - x) * math.fsum(k * (1 - 2 * x)**int(n) for n, k in coefficients.items())


def run(source, historical, out):
    for name, digest in PIN["files"].items():
        if sha(source / name) != digest:
            raise ValueError("WEI_SOURCE_SHA")
    f = PIN["figure2A"]
    old = json.loads(historical.read_text())
    if old["Wei"]["passes_anchor_17_meV"] is not False:
        raise ValueError("HISTORICAL_R9_RESULT_DRIFT")
    p = json.loads((HERE.parent / "r6_t0_r9/core_pin.json").read_text())
    calibration_y, calibration_80 = f["y_pixels_for_0_and_80"]
    y_scale = 80 / (calibration_y - calibration_80)
    x_error = (f["center_error_px"][0] + 2 * f["axis_assignment_error_px"]) / (
        f["x_pixels_for_0_and_1"][1] - f["x_pixels_for_0_and_1"][0])
    report = []
    for phase, x, y in f["points_phase_nominal_x_and_marker_y_pixels"]:
        target = (calibration_y - y) * y_scale
        coeff = p["mixing_enthalpy_coefficients_meV_atom"][phase]
        value = fit(coeff, x)
        left, right = x - x_error, x + x_error
        # Interior extrema and endpoints bound the composition contribution.
        X = Polynomial([0, 1])
        h = X*(1-X)*sum(k*(1-2*X)**int(n) for n,k in coeff.items())
        extremal = [left, right] + [z.real for z in h.deriv().roots()
                                    if abs(z.imag) < 1e-9 and left < z.real < right]
        digit = y_scale * (f["center_error_px"][1] + 2 * f["axis_assignment_error_px"]) + max(
            abs(fit(coeff, z) - value) for z in extremal)
        delta = abs(target - value)
        verdict = ("COMPATIBLE" if delta + digit < 2 else
                   "DISCREPANCY" if delta - digit >= 2 else "UNRESOLVED_AT_SOURCE_TOLERANCE")
        report.append(dict(phase=phase,x=x,pixel_y=y,digitized=target,fit=value,error=delta,
                           digitization_bound_meV_atom=digit,verdict=verdict))
    runs = {"bcc": [8.7093, 8.7132, 8.7094, 8.7104], "hcp": [8.5167,8.5169,8.5171,8.5170],
            "fcc": [8.5439,8.5435,8.5438,8.5426]}
    result = dict(
        historical_r9_sha256=sha(historical), historical_R9_verdict=old["Wei"]["passes_anchor_17_meV"],
        figure1A=dict(quantity="average potential energy MC+AIMD minus AIMD at fixed T and V, bcc Fe90Ni10",
                      value_meV_atom=-17, accepted_as_mixing_enthalpy_comparator=False),
        supplement_S1=dict(quantity="separate approximate hcp–bcc mixing-enthalpy difference",approx_gap_meV_atom=17,
                           tabulated_quantity="absolute enthalpy of alloy runs, not mixing enthalpy",
                           table_eV_atom={phase:dict(values=a,mean=statistics.mean(a),sample_sd=statistics.stdev(a))
                                          for phase,a in runs.items()}),
        phase_specific_figure2A=report, unresolved_markers=f["unresolved"], source_tolerance_meV_atom=2,
        pure_Gibbs="Figure 3 displays relative curves; no tabulated common pure-phase endpoint functions and composition-dependent FEP corrections acquired; no independent diagram produced",
        domain=dict(pressure_Pa=323e9,temperature_K=6000,all_path_EOS_admitted=False),
        sun=PIN["sun"],atomistic_executions=0)
    with out.open("x") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write("\n")

if __name__ == "__main__":
    run(*(Path(p) for p in sys.argv[1:]))
