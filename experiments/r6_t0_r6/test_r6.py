import numpy as np
import pytest
from inventory import candidates
from komabayashi import volume,mix
from p3 import admit,semantics,energy_fixture
from thermal import Enthalpy,creep_rate,heat_w,g43_transfer
from pmelts_run import weights_to_elements


def test_differentiated_candidate_balances():
    rows=candidates()
    assert len({r["alternative"] for r in rows})==3
    assert max(r["balance"] for r in rows)<=1e-10
    rejected=next(r for r in rows if r["alternative"]=="REFERENCE_METAL_CONTROL" and r["metal_mass_prior"]==.4)
    assert not rejected["nonnegative"]
    assert all(r["crust"] is None and r["surface"] is None for r in rows)


def test_komabayashi_published_control():
    got=mix(330e9,5000,.9,"cold_ratio")
    assert max(abs(got/[4.45,1201.5,.83]-1))<.02
    with pytest.raises(ValueError,match="DOMAIN"):
        volume("hcp",400e9,5000,"cold_ratio")


def test_pmelts_oxide_names_do_not_change_mass():
    assert np.array_equal(weights_to_elements({"SiO2":11}),weights_to_elements({"sio2":11}))
    assert abs(weights_to_elements({"Fe2O3":8}).sum()-8)<1e-12
    with pytest.raises(ValueError):
        weights_to_elements({"unmapped":8})


def test_enthalpy_roundtrip_and_radioactivity():
    phase=Enthalpy(1000,1200,2000,3e5)
    T,x=phase.inverse(2.15e6)
    assert T==2000 and x==.5
    assert phase.evaluate(T,x)==2.15e6
    assert heat_w("U238",1,4.468e9)==heat_w("U238",1,0)/2
    with pytest.raises(ValueError,match="UNKNOWN"):
        heat_w("U238",None,0)


def test_rheology_and_source_masks():
    assert creep_rate(-2,1,1000,[(5,1,0,0,0,0)],1,0)==-10
    assert g43_transfer([{"id":9,"mask":"D12_EXCLUDED"}])[0]["outward_W"] is None
    with pytest.raises(ValueError,match="UNBOUND"):
        g43_transfer([{"id":9,"mask":"SUPPORTED"}])


def test_product_and_precision_gates(tmp_path):
    x=admit("T0-R",{},tmp_path)
    assert not x["admitted"] and "AUTHOR_APPROVAL" in x["missing"]
    assert semantics("native_bytes",{}, {})=="missing_resolution"
    assert semantics("interpolation",{"checkpoint_sha":"p"}, {})=="derived_refinement"
    assert semantics("native_replay",{"checkpoint_sha":"p"},{"checkpoint_sha":"c"})=="missing_resolution"
    assert semantics("native_bytes",{"checkpoint_sha":"a"},{"checkpoint_sha":"a"})=="stored_exact"


def test_minimum_pair_closure():
    row=energy_fixture()
    assert row["energy"]["pass_budget"] and row["physical_boundary_law"] is None
    for stock in row["stock"].values():
        assert abs(sum(stock.values())-20)<1e-10


def test_conductive_layers_conserve_face_power():
    from thermal import conductive
    result=conductive(2100,1800,[500,500],[3.,4.1])
    assert result["error_relative"]<=1e-10
    assert result["interface_T_K"][-1]==1800
    with pytest.raises(ValueError,match="INVALID_THERMAL_LAYER"):
        conductive(900,850,[3],[0])
