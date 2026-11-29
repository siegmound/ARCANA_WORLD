import math

import numpy as np
import pytest

from geography import shell
from geo_stocks import SALT, solutes


def test_exact_shell_and_stability():
    assert shell(2.,1.) == pytest.approx(7./3.)
    radius=6371000.
    assert shell(radius,radius-1.) == pytest.approx(radius**2-radius+1./3.)
    assert shell(radius,radius) == 0.
    with pytest.raises(ValueError,match="SHELL_DOMAIN"):
        shell(radius-1,radius)


def test_seawater_charge_and_element_ownership():
    assert sum(row[2] for row in SALT["rows"])==0
    elem=solutes()
    assert math.fsum(elem.values())==pytest.approx(1.)
    assert elem["Cl"]==pytest.approx(.5503396)
    assert elem["Na"]==pytest.approx(.3065958)
    assert elem["H"]>0 and elem["O"]>0
    assert elem["S"]<.0771319


def test_vector_shell_does_not_modify_geometry():
    a=np.array([1.,1.5])
    b=a.copy()
    out=shell(2.,a)
    assert out[0]>out[1]
    assert np.array_equal(a,b)
