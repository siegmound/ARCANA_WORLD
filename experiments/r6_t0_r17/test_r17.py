import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

HERE = Path(__file__).resolve().parent


def test_restore_contract():
    root = os.environ.get("ARCANA_R17_RESTORE_ROOT")
    if not root:
        pytest.skip("Set ARCANA_R17_RESTORE_ROOT to the R17 evidence root")
    parsed = json.loads(subprocess.check_output([sys.executable, str(HERE / "verify.py"), root]))
    assert parsed["experimental_states"] == 14


def test_r17_conserves_provider_inventory():
    path = HERE.parents[1] / "docs/strategy/R6_WORLD_HISTORY_CORE_CAPABILITY_RECONCILIATION.json"
    matrix = json.loads(path.read_text())
    assert len(matrix["r15_provider_assessment"]["providers"]) == len(matrix["r16_provider_assessment"]["providers"]) == 20
    assert all(not row["production_admitted"] for row in matrix["r16_provider_assessment"]["providers"])
    assert not matrix["r17_updates"]["production_authorized"]
    assert set(matrix["r17_updates"]["provider_deltas"]) <= {row["provider"] for row in matrix["r16_provider_assessment"]["providers"]}
