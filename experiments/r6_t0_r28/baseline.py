"""Rebind R28 to the complete, verified R27 archives and sources."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PARENT = REPO.parent / "ARCANA_R6_T0_R27_DELIVERY_NEW01"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text())


def baseline(work):
    from arcana_g47_archive import extract

    contract = read(HERE / "contract.json")
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip() == contract["scientific_parent"]
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PARENT/"github-remote-fresh",
                                   text=True).strip() == contract["evidence_parent"]
    checked = {}
    for kind in ("FAIR", "GitHub"):
        label = kind.lower()
        manifest, digest, entries = contract[f"R27_{kind}"]
        path = PARENT / f"r27-{label}.tar.zst"
        assert sha(path) == digest
        [verified] = extract(path, work / f"parent-{label}")
        assert verified["files"] == entries and verified["manifest_sha256"] == manifest
        checked[kind] = verified | {"archive_sha256": digest}
    prior = read(REPO/"experiments/r6_t0_r27/receipt.json")
    return {"scientific_parent": contract["scientific_parent"], "evidence_parent": contract["evidence_parent"],
            "authority_statement": contract["authority_statement"], "authority_binding": contract["authority_binding"],
            "R28_contract_sha256": sha(HERE/"contract.json"), "archives": checked,
            "prior_attempt_accounting": prior["resources"]["model_runs"],
            "prior_failed_receipts": prior["failed_authorized_attempts_in_FAIR"],
            "CANON_R_G_SCOPE": "PASS", "T0_R_D": "CLOSED_1_OF_8", "M01": 0, "WORLD_HISTORY_advances": 0}


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent/"r6_thermo_provider_pilot_v1"))
    work = Path(sys.argv[1]).resolve()
    with (work/"baseline.json").open("x") as stream:
        json.dump(baseline(work), stream, indent=2)
        stream.write("\n")
