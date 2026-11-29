import json
import multiprocessing as mp
import time

import numpy as np
import pytest

from static_audit import layer, reduced_audit
from postflight import read_state
from reduced import Executor, STENCIL, Task


def test_saved_state_rejects_trailing_or_nonfinite_bytes(tmp_path):
    path = tmp_path / "saved"
    header = np.array([1211214, 2], dtype=">i4").tobytes()
    data = np.array([1., 2.], dtype=">f8").tobytes()
    path.write_bytes(header + data)
    np.testing.assert_array_equal(read_state(path, 2), [1., 2.])
    for malformed in (header + data + b"x", header + data[:-1], header + np.array([1., np.inf], dtype=">f8").tobytes()):
        path.write_bytes(malformed)
        with pytest.raises(ValueError, match="PETSC_STATE_PAYLOAD"):
            read_state(path, 2)


def test_layer_closes_with_declared_storage_and_detects_failed_boundary():
    p = dict(layer1_z0_m=0., layer1_z1_m=2., layer1_c0_k=10., layer1_c1_k_m=1.,
             layer1_c2_k_m2=.25, layer1_c3_k_m3=0., crust_conductivity_w_m_k=2.,
             crust_density_kg_m3=4., crust_cp_j_kg_k=2., crust_heat_production_w_m3=3.,
             transient_rate_k_s=.5, transient_rate_present=1)
    result, _ = layer(p, 1, "crust", (10., 13., 2., 4.), 10.)
    assert result["sensible_enthalpy_relative_to_top_J_m2"] == pytest.approx(64/3)
    assert result["declared_storage_W_m2"] == result["steady_residual_W_m2"] == 8.
    with pytest.raises(ValueError, match="PRE_BOUNDARY_PARITY"):
        layer(p, 1, "crust", (10., 13., 2., 4.1), 10.)


def test_stencil_has_center_and_four_perturbations():
    assert STENCIL == ((40., 1885.), (39.9, 1885.), (40.1, 1885.), (40., 1883.), (40., 1887.))


def test_reduced_identity_rejects_mismatched_candidate_before_inventory(tmp_path):
    p = tmp_path / "reduced.json"
    p.write_text(json.dumps({"candidates": [{"case": Task(("wrong", "id"), None).id}]}))
    with pytest.raises(ValueError, match="REDUCED_CANDIDATE_PAIR"):
        reduced_audit(p, {"rows": [{"family": "nominal", "variant": "balanced"}]})


def wait_for_deadline(delay):
    time.sleep(delay)


def test_executor_timeout_reaps_worker():
    before = {p.pid for p in mp.active_children()}
    with pytest.raises(TimeoutError, match="EXECUTOR_DEADLINE"):
        with Executor(wait_for_deadline, 1, 1, seconds=.5) as executor:
            list(executor.map([Task(("timeout",), 5.)]))
    assert {p.pid for p in mp.active_children()} == before
