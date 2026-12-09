"""Check the exact restored R20 evidence and re-read the archived climate state."""
import json
from pathlib import Path
import sys

import numpy as np
from arcana_worldsim.r6.identity import content_hash, thaw_json
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.store import HistoryStore
from exo_fields import UNITS, from_native
from launch_exo import sha
from reconcile import R14, R14_ISOTOPE

def read(path):
    return json.loads(path.read_text())

def main(root):
    manifest = read(root / "MANIFEST.json")
    paths = {str(p.relative_to(root)): sha(p) for p in root.rglob("*")
             if p.is_file() and p.name != "MANIFEST.json"}
    if paths != manifest["files"]:
        raise ValueError("R20 inventory")
    isotope = read(root / "isotope_reconciliation.json")
    assert isotope["R14_manifest"] == R14 and isotope["identity"]["isotope.json"] == R14_ISOTOPE
    assert len(isotope["cases"]) == 6 and isotope["refits"] == 0 and not isotope["admitted"]
    assert all(c["R13_R19"]["verdict"] == "FAIL" and
               c["direct_T0"]["verdict"] == "PASS_CANDIDATE_FIXED_STOCK" for c in isotope["cases"])
    audit = read(root / "correction/postflight.json")
    assert audit["solver"]["method"] == "HYBRID_SUPERLU_REFINEMENT"
    assert audit["solver"]["R19_FAIL_preserved"] and not audit["solver"]["reference_vector_used"]
    assert all(v["verdict"] == "PASS" and v["limit"] == 1e-10 for v in audit["metrics"].values())
    assert audit["history_S5"]["verdict"] == "FAIL" and audit["MINRES_SPD"] == "UNPROVEN"
    assert read(root / "aspect_abi_NEW01/abi.json")["aspect_native_executions"] == 0
    assert read(root / "nemo_preflight_NEW01/preflight.json")["native_solve"] is False
    assert read(root / "T0_inputs.json")["selected_case"] is None
    remap = read(root / "remap_NEW02/remap.json")
    assert all(max(v["relative_extensive_errors"].values()) <= 1e-12 for v in remap["rows"].values())
    folder = root / "exo_archive_NEW02"
    record = read(folder / "climate.json")
    store = HistoryStore(folder / "history")
    lookup = HistoryQueryService(store).state_at(history_id=record["history_id"], branch_id=record["branch_id"],
                 domain="external_monthly_climate", time_key=record["time_key"])
    state = lookup.state
    assert lookup.status == "FOUND" and str(state.state_id) == record["result"]["state_id"]
    assert state.authority_class.value == "FIXTURE_ONLY" and not state.applicability["canonical"]
    payload = thaw_json(state.value)["variables"]
    assert set(payload) == set(UNITS) and content_hash(payload) == record["result"]["payload_sha256"]
    assert record["native_wrapper_exit_code"] == 1 and not record["diagnostics"]["equilibrium"]
    with np.load(folder / "adapter/native_intervals.npz", allow_pickle=False) as data:
        fields, _, _, _, diagnostics = from_native(data)
    for field in payload:
        np.testing.assert_array_equal(fields[field].reshape(12, -1).T, payload[field])
    assert diagnostics == record["diagnostics"]
    print(f"R20_RESTORE_PASS {len(paths)} files and climate state {state.state_id}")

if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
