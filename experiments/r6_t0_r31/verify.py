"""Verify the frozen public extract or replay its evidence from local FAIR custody."""
import argparse
from pathlib import Path
import subprocess
import sys

from identity import CODE, REPO, read, sha, write

SHARED = ("baseline", "authority", "geometry_preflight", "geometry", "adaptive", "mom6", "climate", "roles",
          "properties", "requirements", "consumers", "history", "common_support", "resources", "regression")
PUBLIC_MEMBERS = {f"{name}.json" for name in SHARED} | {
    "documentation/contract.json", "documentation/admission.md", "science_source_sha256.json", "PUBLICATION_SCOPE.md"
}

sys.path.insert(0, str(CODE.parent / "r6_thermo_provider_pilot_v1"))
from arcana_g47_archive import verify as exact_inventory


def public(root):
    inventory = exact_inventory(root)
    assert inventory["files"] == 19
    assert read(root / "MANIFEST.json")["files"].keys() == PUBLIC_MEMBERS
    assert sha(root / "documentation/contract.json") == sha(CODE / "contract.json")
    for path, digest in read(root / "science_source_sha256.json").items():
        assert Path(path).parent == CODE.relative_to(REPO) and sha(REPO / path) == digest
    return inventory


def replay(root, out):
    import adaptive
    import adjudication as a
    import climate
    import geometry
    from history_r31 import verify_history

    out.mkdir()
    exact_inventory(root)
    calls = {
        "geometry_preflight": geometry.source_preflight,
        "geometry": lambda: geometry.audit(root / "native_geometry_coupon"),
        "adaptive": lambda: adaptive.audit(root / "native_amr_bound_1"),
        "mom6": lambda: a.mom6(root),
        "climate": lambda: climate.audit(root, out),
        "roles": lambda: a.roles(root),
        "properties": lambda: a.properties(root),
        "requirements": lambda: a.requirements(root),
        "consumers": a.consumers,
        "regression": lambda: a.regression(root),
    }
    for key, call in calls.items():
        write(out / f"{key}.json", call())
    assert sha(out / "vertical_columns.npz") == sha(root / "vertical_columns.npz")
    r22 = next((REPO.parent / "ARCANA_R6_T0_R22_DELIVERY_NEW01/extracted").iterdir())
    subprocess.run([sys.executable, str(CODE.parent / "r6_t0_r24/exchange_preflight.py"),
                    str(r22 / "exchange"), str(out / "common_support.json")], check=True)
    matches = {}
    for p in sorted(out.glob("*.json")):
        matches[p.name] = sha(p)
        assert matches[p.name] == sha(root / p.name), p.name
    report = read(root / "history.json")
    verify_history(root, report)
    write(out / "replay-receipt.json", {"report_hash_matches": matches, "scientific_reports_recomputed": len(matches),
                                      "retained_histories": 38, "new_histories": len(report["branches"]),
                                      "query_and_lineage": "PASS", "historical_refinement_anchors": 0})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--replay", type=Path)
    args = parser.parse_args()
    if args.replay:
        replay(args.root, args.replay)
    else:
        import json
        print(json.dumps(public(args.root), indent=2))
