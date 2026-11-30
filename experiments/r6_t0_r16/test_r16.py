import json
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
import pytest
from scipy import sparse

from certificate import structural_max, unchecked_energy


def test_off_block_uses_maximum_absolute_entry():
    matrix = sparse.csr_matrix(([1e-6, -2e-6, 10.], ([2, 3, 0], [2, 3, 3])), shape=(9, 9))
    assert structural_max(matrix, 2, 4, 5) == 2e-6


def test_energy_reports_sign_before_any_clipping():
    matrix = sparse.diags([1., -1.], format="csr")
    signed, bound, classification = unchecked_energy(matrix, np.array([0., 2.]))
    assert signed < -bound
    assert classification == "NEGATIVE_BEYOND_ROUNDING"


def test_independent_contracts_do_not_grant_production():
    suite = Path(__file__).resolve().parent
    proposal = json.loads((suite / "core_effective_proposal.json").read_text())
    assert proposal["status"] == "PROPOSED_INACTIVE"
    assert "M01" in proposal["excluded"]
    assert proposal["current_error_bounds"] == "UNBOUNDED"
    matrix_path = suite.parents[1] / "docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json"
    matrix = json.loads(matrix_path.read_text())
    assert len(matrix["r16_provider_assessment"]["providers"]) == 20
    assert not matrix["scientific_execution_authorized"]


def test_restored_evidence():
    root = os.environ.get("ARCANA_R16_RESTORE_ROOT")
    if root is None:
        pytest.skip("Run with ARCANA_R16_RESTORE_ROOT pointing to the verified evidence root")
    result = subprocess.check_output([sys.executable, str(Path(__file__).with_name("verify.py")), root])
    assert json.loads(result)["provider_states"] == 5
