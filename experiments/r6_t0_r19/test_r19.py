import os
from pathlib import Path
import subprocess
import sys

import pytest

HERE=Path(__file__).resolve().parent


def test_restored_science():
    root=os.environ.get("ARCANA_R19_RESTORE_ROOT")
    if not root:
        pytest.skip("Set ARCANA_R19_RESTORE_ROOT to the R19 bundle")
    output=subprocess.check_output([sys.executable,str(HERE/"verify.py"),root],text=True)
    assert '"infeasible_frozen_joint_stocks": 6' in output


def test_provider_matrix_preserves_r18():
    import json
    matrix=json.loads((HERE.parents[1]/"docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json").read_text())
    assert matrix["r18_updates"]["production_authorized"] is False
    assert matrix["r19_updates"]["production_authorized"] is False
    assert len(matrix["r15_provider_assessment"]["providers"])==20
