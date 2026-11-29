import math
import pytest

from amr import amr,region
from mantle_edges import dry_solidus
from kf import volume,P0,hcp_floor,gibbs
from heat import example,audit,Transfer,Volume
from doro_check import audit as doro


def test_new_amr_nested_background_shrinks():
    for n,count in [(2,62),(4,496)]:
        cells=amr(n)
        assert len(cells)==count
        assert max(c.bounds[0,1]-c.bounds[0,0] for c in cells)==2/n
        assert 0<sum(region(c)=="refined" for c in cells)<count


def test_high_pressure_hcp_volume_fails_closed_at_pressure_path():
    assert volume("hcp",330e9,4900)>0
    assert hcp_floor(4900)[1]>P0
    with pytest.raises(ValueError,match="HCP_REFERENCE_PATH"):
        gibbs("hcp",330e9,4900)


def test_doro_original_phase_failure_reproduced_differentially():
    result=doro()
    assert max(x["integral_relative"] for x in result["phases"].values())<=1e-10
    assert result["fcc_minus_hcp_J_mol"]<-7000


def test_ambient_liquid_volume():
    assert math.isclose(volume("liq",P0,1811),7.957e-6,rel_tol=.001)


def test_conditional_melting_screen():
    assert dry_solidus(1)<1554<dry_solidus(2)
    with pytest.raises(ValueError,match="SCREEN_DOMAIN"):
        dry_solidus(145)


def test_enthalpy_and_double_ownership():
    row=example()
    assert row["pass_budget"] and row["interface_net_W"]==0
    v={"a":Volume(1,0,0),"b":Volume(1,0,0)}
    with pytest.raises(ValueError,match="OWNERSHIP_DUPLICATE"):
        audit(v,[("face","a",0)],[],[Transfer("face","a","a","b",0)],1)
    assert not audit(v,[("source","a",5)],[],[],1)["pass_budget"]
