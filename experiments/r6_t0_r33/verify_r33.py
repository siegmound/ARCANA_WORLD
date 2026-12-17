"""Reconcile R33 reports and verify the exact scoped publication inventory."""
import argparse
import json
from pathlib import Path
import sys

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent/"r6_t0_r31"))
from identity import REPO, git, read, sha, write
sys.path.insert(0, str(CODE.parent/"r6_thermo_provider_pilot_v1"))
from arcana_g47_archive import verify as exact_inventory

R32 = REPO.parent/"ARCANA_R6_T0_R32_DELIVERY_NEW01"
R32_ROOT = "R6_T0_P1R32_20261218_NEW01"
R31_FAIR = REPO.parent/"ARCANA_R6_T0_R31_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R31_20261212_NEW01"
HEAD32 = "3a0ef4c71da988e008b4475d844fef6956c69cc5"
SCI32 = "ba8ba8e78d26c684c163bc670d4b46bc2e40dc43"
EVD32 = "5f99c4498704b2fced92b66b22af0a125d236cc4"
REPORTS = ("baseline", "physical_inputs", "launch", "material_fixture", "aspect", "mom6", "coastal", "history",
           "regression", "resources")
MEMBERS = {f"{key}.json" for key in REPORTS} | {"closure.md", "PUBLICATION_SCOPE.md", "science_source_sha256.json"}


def baseline():
    receipt_file = CODE.parent/"r6_t0_r32/receipt.json"
    receipt = read(receipt_file)
    assert git(REPO, "rev-parse", HEAD32+"^") == SCI32 == receipt["scientific_commit"]
    assert git(R32/"github-remote-fresh", "rev-parse", "HEAD") == EVD32 == receipt["evidence_commit"]
    refs = {branch: sha_ for sha_, branch in (line.split() for line in (R32/"verified-final-remote-refs.txt").read_text().splitlines())}
    assert refs["refs/heads/r6/g36r2-fair-repair-20261127"] == HEAD32
    assert refs["refs/heads/evidence/r6-t0-p1r32-20261218-new01"] == EVD32
    for scope, root, count in (("fair", R32/"fair-fresh-restore"/R32_ROOT, 174),
                               ("github", R32/"github-remote-restore"/R32_ROOT, 13)):
        expected = receipt["archives"][scope]
        actual = exact_inventory(root)
        assert actual["files"] == expected["files"] == count
        assert actual["manifest_sha256"] == expected["manifest_sha256"]
        assert sha(R32/f"r32-{scope}.tar.zst") == expected["archive_sha256"]
    assert receipt["replay"]["R31_inherited_histories_replayed"] == 44
    assert receipt["CANON_R_G_SCOPE"] == "PASS" and receipt["T0_R_D"] == "CLOSED_1_OF_8"
    return {"R32_scientific": SCI32, "R32_evidence": EVD32, "R32_final": HEAD32, "R32_receipt_sha256": sha(receipt_file),
            "R32_archives": receipt["archives"], "inherited_histories": 44, "inherited_WORLD_HISTORY_advancements": 0}


def history():
    from history_r31 import verify_history
    report = read(R31_FAIR/"history.json")
    verify_history(R31_FAIR, report)
    assert report["total_histories"] == 44
    return {"scope": "R27–R31 experimental histories in sealed parent custody, with R32 read-only replay.",
            "query_and_lineage": "PASS", "inherited_histories": 44, "physical_T1": None,
            "historical_anchors_added": 0, "WORLD_HISTORY_advances": 0}


def launch():
    # Physical approval applies to a populated, source-supported contract.
    return {
        "status": "BLOCKED_PHYSICAL_G2_G3_INPUTS",
        "selected_case": "Plate 5 interior, moving material patch",
        "source_geometry": {"nodes": [32793, 32794, 32795, 33153, 33154, 33155, 33513, 33514, 33515],
                            "triangles": [65941, 65942, 65943, 65944, 66661, 66662, 66663, 66664]},
        "initial_physical_state": None, "t0_nominal_age_Ma": 210, "qualified_timestep_s": None,
        "parameter_assumptions": {
            "material_assignment": None, "bounded_constitutive_interval": None, "calibrated_LR_error": None,
            "cut_velocity_or_traction": None, "basal_normal": None, "basal_tangential": None, "mantle_reference_flow": None,
            "constitutive_applicability_s": None, "forcing_applicability_s": None, "physical_trial_authority": None,
        },
        "minimum_exact_decision": [
            "Bind the coupled two-layer strength envelope and its phase, strain-rate, stress, pressure, temperature and hydration support.",
            "Bind a physically supported cut-load field and basal closure on this support, with exclusive GPE ownership, a work/torque audit and expiry.",
            "Freeze numerical and energy tolerances after independent mechanical observations and source errors. Ratify the first exact physical experiment."
        ],
        "admissible_case_alternatives": {
            "plate5_preferred": "Use a bounded common-exponent law on the actual local interval or a qualified separate-law provider. A deforming source case needs an external balance, even if GPE drives the response.",
            "C028_C029": "Also bind contact accommodation, distinct sided ownership and a fault law or validated solid contact.",
        },
        "dt_rule": {"kind": "minimum_of_positive_independent_applicable_bounds",
                    "limits": ["forcing", "constitutive", "geometry", "numerical", "contact/event", "truncation", "authorization"],
                    "historical_ceiling_years": 10, "derived": False},
        "g4": "Conservative closed material patch on a reference sphere, exact radial-sector layer volumes, independent density and thermal observations, signed mechanical and heat ledger, event and restart records.",
        "continuation": {"physical_T1": None, "checkpoint": None, "uninterrupted_reference": None,
                         "fixture_replay_has_no_physical_promotion": True},
        "CANON_R_G_SCOPE": "PASS", "T0_R_D": "CLOSED_1_OF_8",
        "M01": 0, "physical_P3_admissions": 0, "WORLD_HISTORY_advances": 0,
    }


def public(root):
    inventory = exact_inventory(root)
    assert inventory["files"] == 13 and read(root/"MANIFEST.json")["files"].keys() == MEMBERS
    for member, digest in read(root/"science_source_sha256.json").items():
        source = REPO/member
        assert source.parent == CODE and sha(source) == digest
    return inventory


def replay(root, out):
    from physical_inputs import audit as force
    from coastal_exchange import audit as coast
    from material_fixture import replay as manufactured
    from mom6_contract_b import result as mom, verify_initial

    inventory = exact_inventory(root)
    out.mkdir()
    target = out/"manufactured"
    target.mkdir()
    assert verify_initial(root) == read(root/"mom6_initial.json")
    calls = {
        "baseline": baseline, "physical_inputs": force, "launch": launch, "material_fixture": lambda: manufactured(target),
        "coastal": coast, "history": history, "mom6": lambda: mom(root),
    }
    validated = {}
    for key, call in calls.items():
        name = f"{key}.json"
        write(out/name, call())
        validated[name] = sha(out/name)
        assert validated[name] == sha(root/name), name
    # The trace report has the native side gates attached after optional runs.
    # Replay the pure offline least-squares computation against the exact
    # R31 geometry and check the raw values and every projected metric.
    from aspect_trace import audit as trace
    trace_output = out/"trace"
    trace_output.mkdir()
    offline = trace(trace_output)
    archived = read(root/"aspect.json")["offline"]
    assert offline == archived
    validated["aspect.json"] = sha(root/"aspect.json")
    write(out/"receipt.json", {"inventory": inventory, "byte_identical_reports": len(calls),
                              "trace_independently_recomputed": True, "matches": validated, "histories": 44})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--replay", type=Path)
    parser.add_argument("--bind", choices=["baseline", "history", "launch"])
    args = parser.parse_args()
    if args.replay:
        replay(args.root, args.replay)
    elif args.bind:
        write(args.root/f"{args.bind}.json", {"baseline": baseline, "history": history, "launch": launch}[args.bind]())
    else:
        print(json.dumps(public(args.root), indent=2))
