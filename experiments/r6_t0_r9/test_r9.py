import math
import pytest

from r9_manufactured import run
from speciation import isotope_age,move
from tracers import partition,viscosity

def test_compressible_shooting_dependency_fixture(tmp_path):
    run(tmp_path/"radial.json")

def test_trace_partition_debit_and_static_mixture():
    p=partition(1e-4,100.,.08,.003)
    assert p["liquid_kg"]+p["solid_kg"]==pytest.approx(1e-4)
    assert p["C_solid_kg_kg"]/p["C_liquid_kg_kg"]==pytest.approx(.003)
    rows={"a":{"Cl":1.},"b":{"Cl":.01}}
    move(rows,"a","b","Cl",.1)
    assert math.fsum(v["Cl"] for v in rows.values())==pytest.approx(1.01)
    with pytest.raises(ValueError,match="STOCK_DEBIT"):
        move(rows,"a","b","Cl",1.)
    lo,hi=viscosity([(.5,1.),(.5,3.)])
    assert (lo,hi)==pytest.approx((1.5,2.))
    with pytest.raises(ValueError,match="ASSEMBLAGE_DOMAIN"):
        viscosity([(.6,1.),(.5,3.)])

def test_210_ma_isotope_parent_roundtrip():
    x=isotope_age({"test":{"K40":1.,"U235":1.,"U238":1.,"Th232":1.}})["test"]
    assert x["U235"]["factor"]>x["K40"]["factor"]>x["U238"]["factor"]>x["Th232"]["factor"]>1.
    assert all(v["reconstructed_parent"]/v["factor"]==pytest.approx(v["today"]) for v in x.values())

def test_anchor_rejects_eos_extrapolation_and_keeps_source_disagreement():
    from providers import wei
    x=wei("hcp",.1,323e9,6000)-wei("bcc",.1,323e9,6000)
    assert x==pytest.approx(24.75201098545)
    with pytest.raises(ValueError,match="WEI_ANCHOR_DOMAIN"):
        wei("hcp",.1,324e9,6000)
