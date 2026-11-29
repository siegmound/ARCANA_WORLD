"""Check sealed R13 evidence receipts and reproduce key cross-checks from payloads."""
import argparse
from pathlib import Path
import re

from static_audit import check, digest, load, PIN, restore


def verify(wip, resumed, restored):
    tol = PIN["distributed_PC"]["true_residual"]
    pc = wip/"pc_retry"
    post = load(resumed/"postflight/postflight.json")
    assert post["operator_sha256"] == digest(pc/"frozen.petsc")
    assert not post["all_historical_coefficient_pass"]
    for name, iterations in (("exact",139),("pressure",293),("rational",320)):
        saved = load(pc/f"{name}.json")
        case = post["cases"][name]
        assert saved == case["saved_solver_report"]
        assert saved["iterations"] == iterations and saved["reason"] > 0
        assert saved["positivity_min_sample"] > 0 and case["mechanical_pass"]
        assert case["relative_residual"] < tol and not case["historical_coefficient_pass"]
        assert abs(saved["relative_original_residual"]-case["relative_residual"]) < 1e-14
    amg = load(pc/"amg.json")
    assert amg["iterations"] == 0 and amg["positivity_min_sample"] < 0 and not (pc/"amg.state").exists()
    log = (resumed/"gamg_decomposition/action.log").read_text()
    blocks = {name:float(q) for name,q in re.findall(r"^block (\S+) (\S+) \S+$", log, re.M)}
    assert blocks["nodal"] < 0 and all(x > 0 for key,x in blocks.items() if key != "nodal")
    total, _ = re.search(r"^total (\S+) (\S+)$", log, re.M).groups()
    assert check(sum(blocks.values()),float(total)) and check(float(total),amg["positivity_min_sample"])
    levels = [(int(level),float(q),float(en),float(rayleigh)) for level,q,en,rayleigh in re.findall(
        r"^level (\d+) size \d+ diagonal_min \S+ action_quadratic (\S+) symmetric_smoothing_energy (\S+) scaled_top_Rayleigh (\S+)$", log, re.M)]
    assert [x[0] for x in levels] == [2,1,0]
    assert check(levels[0][2]+levels[1][2]+levels[2][1], blocks["nodal"])
    assert levels[0][2] < 0 and min(levels[1][2],levels[2][1]) > 0
    intervals = [float(x) for x in re.findall(r"eigenvalue estimates used:.*max = (\S+)", log)]
    assert 1.01 * intervals[0] > levels[1][3] and 2 * intervals[1] < levels[0][3]
    assert "Exit status: 0" in log
    norm = load(pc/"blocks/norm.json")
    assert len((pc/"blocks/rational_weights.txt").read_text().splitlines()) == PIN["distributed_PC"]["trace_poles"]
    fields = (wip/"local/cells.txt").read_text().splitlines()
    local = load(wip/"local_compare.json")
    assert len(fields) == len(local) * 108
    assert [int(fields[108*i].split()[0]) for i in range(len(local))] == PIN["local_assembly"]["cell_ordinals"]
    for sample in local:
        assert sample["blocks"]["primal"]["relative"] < 1e-13
        for selected in sample["selected_entries"]:
            assert max(selected["G49_error"],selected["S5_error"]) < 1e-13
    assert "broadcast" in (wip/"surface.log").read_text()
    receipt = restore(wip/"surface_retry",restored)
    independent = load(resumed/"static_final/static_audit.json")
    assert receipt == independent["history"] and receipt["chunks"] == 41
    assert independent["surface"]["relative_air_mass_error_64_point"] < tol
    assert len(independent["reduced"]) == len(independent["radiogenic"]) == 6
    assert all(v["qualified"] for v in independent["reduced"].values())
    assert all(not v["joint_T0_element_and_parent_budget_pass"] for v in independent["radiogenic"].values())
    columns = independent["thermal"]["columns"]
    assert [item["node"] for item in columns] == PIN["thermal"]["nodes"]
    assert [item["declared_PRE_storage_balance_pass"] for item in columns] == [False,True]
    assert independent["thermal"]["physical_elapsed_time_s"] == 0
    print("R13_VERIFIED", receipt["chunks"], len(local), len(post["cases"]), len(norm))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("wip","resumed","restored"):
        parser.add_argument(name,type=Path)
    options = parser.parse_args()
    verify(options.wip,options.resumed,options.restored)
