import numpy as np
import pytest

from radial import Calls, EOS
from radial_fixtures import cert, run, synthetic
from stocks import scenario, solve
from coupons import tensor_creep

def test_source_independent_elemental_feasibility_and_control():
    bulk=scenario((1,1))
    assert bulk["O"]==.297
    result=solve(bulk,.04)
    assert result["feasible"] and result["max_element_relative"]<1e-10
    assert result["allocation_kg_per_kg"]["hydrosphere"]["H"]>0
    assert result["allocation_kg_per_kg"]["atmosphere"]["N"]>0
    assert not solve(bulk,.04,forbid_core_si=True)["feasible"]

def test_radial_analytical_and_negative_domain_cases(tmp_path):
    run(tmp_path/"report.json")
    domain=dict(p_pa=[0,2],t_k=[1,3],composition_ids=["inner"],
                axes=[[0,1,2],[1,2,3]],cells={"inner":[[True,False],[False,True]]})
    provider=EOS(synthetic,cert(domain),Calls())
    assert provider(.5,1.5,"inner")[0]==5400
    with pytest.raises(ValueError,match="EOS_INTERNAL_GAP"):
        provider(.5,2.5,"inner")

def test_objective_tensor_and_hydrostatic_limit():
    a=np.diag([70e6,-35e6,-35e6])
    state=(2e9,1473,.001,0,"olivine_HK03_comparison")
    x=tensor_creep(a,*state)
    assert np.trace(x["rate"])==pytest.approx(0)
    assert x["power"]==pytest.approx(x["q"]*x["equivalent_rate"])
    assert tensor_creep(np.eye(3)*1e9,*state)["power"]==0
    with pytest.raises(ValueError,match="DOMAIN"):
        tensor_creep(np.eye(3)*1e9,9e9,*state[1:])

def test_stock_postflight_detects_missing_water_and_surplus_isotope():
    from radial import stock_postflight
    h=2.01588/18.01528
    stripped={"H":0.,"O":0.,"Fe":0.}
    bulk={"H":.1*h,"O":.1*(1-h),"Fe":.9}
    split={name:dict(stripped) for name in ("core","mantle","crust","hydrosphere","atmosphere")}
    split["core"]["Fe"]=.9
    split["hydrosphere"].update(H=bulk["H"],O=bulk["O"])
    args=(bulk,split,{"mantle":0.,"crust":0.})
    assert stock_postflight(*args,.1,{})["passed"]
    assert not stock_postflight(*args,.2,{})["passed"]
    assert not stock_postflight(*args,.1,{"core":{"Fe":{"example":.95}}})["passed"]
