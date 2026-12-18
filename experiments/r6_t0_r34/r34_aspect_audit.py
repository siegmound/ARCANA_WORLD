"""Re-adjudicate the retained serial ASPECT attempt against its frozen gates."""
from pathlib import Path
import sys

import numpy as np

from native_cases import read, sha, write
from adaptive import audit as r31_audit


def audit(work):
    case = work/"native_amr_trace_1"
    frozen = read(work/"native_contract.json")["aspect"]
    assert sha(case/"input.prm") == frozen["input_sha256_by_ranks"]["1"]
    for name,digest in frozen["plugins"].items():
        assert sha(case/name) == digest
    report = r31_audit(case)
    state = np.loadtxt(case/"output/G46_s0_r0_STATE.dat")
    state = state[state[:,0].argsort()]
    path = work/"aspect_corrected_trace.npz"
    assert sha(path) == frozen["R33_trace_sha256"]
    with np.load(path) as trace:
        ids = trace["ids"]
        assert np.array_equal(state[ids,0],ids)
        report["independent_native_trace_max_error_m_s"] = float(np.max(abs(state[ids,5]-trace["velocity_m_s"])))
        report["native_trace_dofs"] = len(ids)
    report["native_exit"] = read(case/"RUN_EXIT.json")["exit_code"]
    if (report["native_exit"] or report["independent_native_trace_max_error_m_s"] > frozen["gates"]["native_trace_abs_m_s"]
            or report["compatibility_attribution"]["nonlinear_convergence_warning"]):
        report["verdict"] = "FAIL_NATIVE_SERIAL_GATE"
        report["dependent_AMR_MPI"] = "BLOCKED_SERIAL_PREDECESSOR"
    return report


def summary(report):
    measurements = report["corrected_report"]
    interface = measurements["interface"]
    metrics = {k:interface[k] for k in ("pairs","signed_integrated_force_residual","signed_integrated_work_residual")}
    metrics["full_native_condensed_matrix_relative"] = measurements["full_native_condensed_matrix_relative"]
    metrics["Q5_Q7_operator_aggregate"] = {k:v["residual"]["final"]["aggregate"]
                                       for k,v in measurements["Q5_Q7"].items()}
    keep = ("verdict","native_exit","operator_pass","historical_traction_pass","R29_fail_preserved","dependent_AMR_MPI",
            "independent_native_trace_max_error_m_s","native_trace_dofs","same_187_owned_cells","same_13_refined_parents")
    return {k:report[k] for k in keep} | {"measurements":metrics,
            "serial_attempts":1,"MPI_attempts":0,"force_and_work_threshold":1e-4}


if __name__ == "__main__":
    write(Path(sys.argv[2]),audit(Path(sys.argv[1])))
