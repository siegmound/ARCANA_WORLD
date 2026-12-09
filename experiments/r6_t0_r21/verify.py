"""Verify the restored exact R21 bundle and the two archived provider states."""
import json
from pathlib import Path
import sys
import numpy as np
from arcana_worldsim.r6.identity import content_hash, thaw_json
from arcana_worldsim.r6.query import HistoryQueryService
from arcana_worldsim.r6.store import HistoryStore
from exo_audit import compare, restart, scalar
from exo_products import unpack
from publish import validate, sha

def read(path):
    return json.loads(path.read_text())

def main(root):
    manifest = read(root/"MANIFEST.json")["files"]
    actual = {str(p.relative_to(root)):sha(p) for p in root.rglob("*")
              if p.is_file() and p!=root/"MANIFEST.json"}
    if actual != manifest:
        raise ValueError("R21 exact inventory mismatch")
    climate = read(root/"exo_continue/conservation.json")
    cont, split = [restart(root/f"exo_continue/{side}/model/plasim_status") for side in ("continuous","split_b")]
    assert scalar(cont,"nstep") == scalar(split,"nstep") == 23360
    assert compare(cont,split,1e-10,1e-14) == climate["records"]
    assert climate["external_native_checkpoint_read_write"] == "PASS"
    assert climate["same_runtime_continuous_vs_segmented"] == "FAIL"
    assert set(climate["full_closure"].values()) == {"UNBOUNDED"}
    post = root/"exo_post_NEW01"
    with np.load(post/"MOST.00000.npz",allow_pickle=False) as data, np.load(post/"MOST.00000_metadata.npz",allow_pickle=False) as meta:
        arrays,_,_,_ = unpack(data,meta)
        climate_json = read(post/"result.json")
        for field in arrays:
            np.testing.assert_array_equal(arrays[field].reshape(2,-1).T, climate_json["variables"][field])
    nemo = read(root/"papa_budget_native_terms.json")["diagnostics"]
    assert nemo["diagnostic_only_restart_exact"] and nemo["heat"]["pass_scoped"] and nemo["freshwater"]["pass_scoped"]
    assert not nemo["salt"]["pass_scoped"] and nemo["kt"] == 240
    assert sha(root/"nemo_run_NEW02/C1D_PAPA_00000240_restart.nc") == sha(root/"nemo_run_NEW03/C1D_PAPA_00000240_restart.nc")
    for folder in ("netcdff_rebuild_NEW01","xios_build_NEW03","nemo_build_NEW01","nemo_run_NEW03"):
        exit = read(root/folder/"RUN_EXIT.json")
        assert exit["exit_code"] == 0 and not exit["remaining"]
    for path in root.glob("**/RUN_EXIT.json"):
        assert not read(path)["remaining"], path
    assert "v = 11, 12" in (root/"netcdf_test_NEW04/STDOUT.txt").read_text()
    assert "v = 11, 12" in (root/"netcdff_rebuild_NEW01/STDOUT.txt").read_text()
    base = root/"provider_products_NEW02"
    record = read(base/"publication.json")
    query = HistoryQueryService(HistoryStore(base/"history"))
    for name,value in record["products"].items():
        state = query.state_at(history_id=record["history_id"],branch_id=record["branch_id"],
                               domain=name,time_key=value["time_key"])
        assert state.status == "FOUND" and str(state.state.state_id)==value["state_id"]
        assert state.state.authority_class.value == "FIXTURE_ONLY"
        payload = validate(read(base/name/"result.json"))
        assert content_hash(payload) == value["payload_sha256"]
        assert content_hash(thaw_json(state.state.value)["variables"]) == value["payload_sha256"]
    assert len(record["products"]) == 2
    print(f"R21_RESTORE_PASS {len(actual)} files, two fixture states, restart parity and scoped ocean budgets")

if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
