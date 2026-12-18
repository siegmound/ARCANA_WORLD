"""Verify the R34 publication inventory and replay the retained observations."""
import argparse
import json
from pathlib import Path
import sys

from native_cases import CODE, REPO, R33_FAIR, exact_inventory, read, sha, verify_baseline, write
from r34_aspect_audit import audit as aspect, summary
from aspect_trace import audit as prior_trace
from r34_climate import audit as climate
from material_fixture import replay as material
from r34_mom6_audit import audit as mom6
from r34_physical import audit as physical
from verify_r33 import history

CAMPAIGN = "R6_T0_P1R34_20261218_NEW01"
REPORTS = ("baseline", "physical", "aspect", "mom6", "climate", "g4", "history", "regression", "resources", "runtime")
MEMBERS = {f"{name}.json" for name in REPORTS} | {"closure.md","PUBLICATION_SCOPE.md","science_source_sha256.json"}
SOURCE_FILES = ("native_cases.py","r34_physical.py","r34_aspect_audit.py","r34_mom6_audit.py","r34_climate.py",
                "fractional_exchange.f90","verify_r34.py","RESTORE.md")


def public(root):
    inventory = exact_inventory(root)
    assert inventory["files"] == len(MEMBERS) and read(root/"MANIFEST.json")["files"].keys() == MEMBERS
    source = read(root/"science_source_sha256.json")
    assert set(source) == {str((CODE/name).relative_to(REPO)) for name in SOURCE_FILES}
    for path, digest in source.items():
        assert sha(REPO/path) == digest
    return inventory


def replay(root, out, raw=None):
    if raw is not None:
        exact_inventory(raw)
    inventory = public(root) if root != raw else exact_inventory(root)
    out.mkdir()
    target = out/"g4"
    target.mkdir()
    trace = out/"r33-trace"
    trace.mkdir()
    assert prior_trace(trace) == read(R33_FAIR/"aspect.json")["offline"]
    calls = {"baseline":verify_baseline,"physical":physical,"g4":lambda:material(target),"history":history}
    if raw is not None:
        calls |= {"aspect":lambda:summary(aspect(raw)),"mom6":lambda:mom6(raw),
                  "climate":lambda:climate(raw/"fractional")}
    matches = {}
    for key, call in calls.items():
        name = f"{key}.json"
        write(out/name, call())
        matches[name] = sha(out/name)
        assert matches[name] == sha(root/name), name
    report = {"inventory":inventory,"byte_identical_reports":len(matches),"matches":matches,"histories":44,
              "R33_trace_recomputed":True,"used_FAIR_raw":raw is not None}
    write(out/"receipt.json",report)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root",type=Path)
    parser.add_argument("--replay",type=Path)
    parser.add_argument("--raw",type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(args.root,args.replay,args.raw) if args.replay else public(args.root),indent=2))
