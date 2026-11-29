from manufactured import pressure,gradient,uniform
from iron import PHASES,kf_ambient
from closure import thermal_fixture,phase_order
from mantle import pair
import numpy as np
import pytest


def test_pressure_gradient_and_nonzero_boundary():
    x=np.array([[0.,0.,1.],[0.,0.,2.]])
    directions=np.eye(3)
    assert min(abs(pressure(x)))>.1
    for j,e in enumerate(directions):
        delta=(pressure(x+1e-5*e)-pressure(x-1e-5*e))/2e-5
        assert np.max(abs(delta-gradient(x)[:,j]))<1e-10


def test_isotropic_size_and_radii():
    cells=uniform((4,4,4))
    assert len(cells)==384
    radial=[c.bounds[2].tolist() for c in cells]
    assert radial.count([0,.25])==96


def test_iron_scope_and_phase_gauge():
    for phase in PHASES.values():
        d=phase.state(125e9,4033)
        assert d["KT"]>0 and d["pressure_error_Pa"]<1
    assert abs(PHASES["liq"].state(125e9,4033)["G"]-PHASES["hcp"].state(125e9,4033)["G"])<10
    with pytest.raises(ValueError,match="PUBLISHED_DOMAIN"):
        PHASES["hcp"].state(328.9e9,6100)
    with pytest.raises(ValueError,match="KF_LIQUID_TABLE_DOMAIN"):
        kf_ambient("liq",1000)


def test_pairwise_crossing_retains_failed_phase_order():
    near=phase_order()
    statuses={tuple(x["pair"]):x["status"] for x in near[1]["crossings"]}
    assert statuses[("hcp","liq")]=="METASTABLE_PAIRWISE"


def test_heat_budget_conservative():
    case=thermal_fixture(2400,2000,[.4,.2,.4],[31,17])
    assert max(abs(x) for x in case["power_residuals_W"])<1e-10
    assert case["interface_W"]>0
    with pytest.raises(ValueError,match="NONPOSITIVE_RESISTANCE"):
        thermal_fixture(2400,2000,[.4,0,.4],[31,17])


def test_failed_inputs_never_interpolate():
    assert pair({"pass_local":False},{"pass_local":True,"property_pass":True})["phases"] is None
