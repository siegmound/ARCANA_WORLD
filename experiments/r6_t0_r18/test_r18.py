import os
from pathlib import Path
import subprocess
import sys

import pytest

HERE=Path(__file__).resolve().parent


def test_restored_reports_and_checkpoint():
    root=os.environ.get("ARCANA_R18_RESTORE_ROOT")
    if not root:
        pytest.skip("Point ARCANA_R18_RESTORE_ROOT at the restored bundle")
    checked=subprocess.check_output([sys.executable,str(HERE/"verify.py"),root],text=True)
    assert '"replay": "VERIFIED"' in checked


def test_authority_cannot_admit_an_unidentified_operator():
    from activation import authorize, binding

    root=os.environ.get("ARCANA_R18_RESTORE_ROOT")
    if not root:
        pytest.skip("Point ARCANA_R18_RESTORE_ROOT at the restored bundle")
    parent=Path(root)/"parent_R16"
    operator=binding(parent)["operators"]["496"]["4"]
    for cells,ranks,orders,identity in ((999,4,(16,20,24),None),(496,4,(16,20,24),"0"*64),
        (496,16,(16,20,24),operator),(496,4,(24,),operator),(62,4,(16,20,24),operator)):
        with pytest.raises(ValueError,match="OUTSIDE_CERTIFIED_SCOPE"):
            authorize(parent,cells=cells,rank=ranks,orders=orders,operator_sha256=identity)
