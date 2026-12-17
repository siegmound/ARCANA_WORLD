"""Verify the exact public extract and replay applicable FAIR reports."""
import argparse
import json
from pathlib import Path
import sys

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent / "r6_t0_r31"))
from identity import REPO, read, sha, write
sys.path.insert(0, str(CODE.parent / "r6_thermo_provider_pilot_v1"))
from arcana_g47_archive import verify as exact_inventory

REPORTS = (
    "baseline", "regional", "launch", "dependencies", "aspect", "mom6", "coastal", "history",
    "regressions", "resources",
)
PUBLIC_MEMBERS = {f"{name}.json" for name in REPORTS} | {"closure.md", "PUBLICATION_SCOPE.md", "science_source_sha256.json"}


def public(root):
    inventory = exact_inventory(root)
    assert inventory["files"] == 13
    assert read(root / "MANIFEST.json")["files"].keys() == PUBLIC_MEMBERS
    for name, digest in read(root / "science_source_sha256.json").items():
        source = REPO / name
        assert source.parent == CODE and sha(source) == digest
    return inventory


def coast_check(root):
    import numpy as np
    from scipy import sparse
    from math import pi
    # Open only the transparent archive arrays. The clipped triangle sums and
    # independently known Gaussian areas must agree with the reported gates.
    old = root / "coastal_64_128/coastal_support.npz"
    new = root / "coastal_support.npz"
    report = read(root / "coastal.json")
    assert sha(new) == report["coastal_support_sha256"]
    assert sha(root/"coastal_64_128/coastal.json") == report["prior_partial_report_sha256"]
    with np.load(old) as coarse, np.load(new) as fine:
        assert np.array_equal(coarse["cell_angle"], fine["cell_angle"])
        matrices = [sparse.csr_matrix((arr["weights"], arr["triangles"], arr["pointers"]), shape=(8192, 128880))
                    for arr in (coarse, fine)]
        areas = fine["land_wet_angle"]
        assert np.all(areas >= 0)
        weights = fine["cell_angle"]
        delta = np.max(np.asarray(abs(matrices[1]-matrices[0]).sum(axis=1)).ravel()/weights)
        geo = report["higher_gaussian_64x128"]
        assert delta == geo["arc_subdivision_row_delta"]
        assert np.max(abs(areas.sum(axis=1)-weights)/weights) == geo["max_target_relative_area_defect"]
        assert np.count_nonzero((areas > 0).all(axis=1)) == geo["mixed_cells"]
        assert np.minimum(*areas.T).sum()/(4*pi) == geo["planet_fraction_minority"]
    return sha(root / "coastal.json")


def replay(root, out):
    import aspect_lift
    import readiness
    import regional

    inventory = exact_inventory(root)
    out.mkdir()
    calls = {
        "baseline": readiness.baseline, "regional": regional.audit,
        "launch": lambda: readiness.launch(root), "dependencies": lambda: readiness.graph(root),
        "aspect": aspect_lift.audit, "mom6": lambda: readiness.mom6(root),
        "history": readiness.check_history,
    }
    checks = {}
    for key, call in calls.items():
        dest = out / f"{key}.json"
        write(dest, call())
        checks[dest.name] = sha(dest)
        assert checks[dest.name] == sha(root / dest.name), dest.name
    checks["coastal.json"] = coast_check(root)
    write(out / "receipt.json", {"inventory": inventory, "byte_identical_reports": len(calls),
                                  "coastal_raw_recalculation": "PASS", "matches": checks,
                                  "R31_inherited_histories_replayed": 44})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--replay", type=Path)
    args = parser.parse_args()
    if args.replay:
        replay(args.root, args.replay)
    else:
        print(json.dumps(public(args.root), indent=2))
