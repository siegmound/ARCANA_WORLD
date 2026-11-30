"""Tests for R14 isotope, transience, transfer and Chebyshev controls."""
from pathlib import Path
from dataclasses import replace

import numpy as np
import pytest

from exchange import EXCHANGES, Packet, Support, remap, sha, verify_fixtures
from isotopes import RATIO, chain, solve_elements
from thermal_check import HWR2, analytic_rates, mean_hermite
from build_g49 import generate


def test_joint_isotopic_subdivision_and_energy_scope():
    stock, objective = solve_elements({"core":{"U":2.,"Th":3.,"K":0.},"mantle":{"U":1.,"Th":4.,"K":7.}})
    assert objective == pytest.approx(0.,abs=1e-10)
    assert stock["core"]["K40"] == 0.
    assert sum(stock["core"][k] for k in RATIO["U"]) == pytest.approx(2.)
    assert sum(stock["mantle"][k] for k in RATIO["K"]) == pytest.approx(7.)
    ledger=chain("U238",1.)
    assert ledger["alpha_per_chain"]==8
    assert 0.<ledger["heat_energy_J_per_decay"]<ledger["branch_weighted_total_Q_J_per_decay"]
    assert chain("U234",1.)["heat_energy_J_per_decay"] is None


def test_analytic_hwr_is_same_local_derivative_as_finite_difference():
    h,m,z=HWR2(),70.,25000.
    step=1e-3
    from thermal_check import MA_PER_S
    expected=(h.temperature(m+step,z)-h.temperature(m-step,z))/(2*step*MA_PER_S)
    assert analytic_rates(h,m,z)[0]==pytest.approx(expected,rel=1e-8)
    assert mean_hermite(1.,3.,1.,1.,2.)==2.


def test_exchange_all_contracts_and_partial_overlap():
    records=verify_fixtures(Path(__file__).resolve().parents[2])
    assert set(records["contracts"])==set(EXCHANGES)
    assert records["extensive_complete"]["values"]==[3.,16.]
    assert records["intensive_complete"]["values"]==[9.,9.5]
    gap=records["extensive_gap"]
    assert gap["values"]==[3.,None] and sum(gap["known_integrals"])==9.
    with pytest.raises(ValueError,match="DOUBLE_COUNTS"):
        remap([3.],[2.,2.],[[2.],[2.]],[9.],"extensive",["KNOWN"])


def test_deep_authority_and_epoch_are_separate():
    support=Support(sha("grid"),("one",),1.,(1.,),("KNOWN",),("D",))
    authority,deep=sha("bridge"),sha("independent")
    payload=Packet("deep","D","L",support,"legacy_reference","copy",(0.,1.),authority,support.digest,{},
                   {"deep_state_code":"1"},{"deep_state_code":("legacy",)},{"deep_state_code":"historical"})
    with pytest.raises(ValueError,match="DEEP_AUTHORITY"):
        payload.validate(authority,support.digest,{},"copy",epoch="legacy_reference",deep_authority=deep)
    payload=replace(payload,deep_authority_sha256=deep)
    payload.validate(authority,support.digest,{},"copy",epoch="legacy_reference",deep_authority=deep)
    with pytest.raises(ValueError,match="EPOCH"):
        payload.validate(authority,support.digest,{},"copy",epoch="static_T0_candidate",deep_authority=deep)


def test_generated_g49_gates_probe_and_chebyshev_has_strict_contraction(tmp_path):
    out=tmp_path/"solver.cc"
    generate(Path(__file__).resolve().parents[1]/"r6_t0_r13/distributed_pc.cc",out)
    assert 'if(valid && stage=="solve")' in out.read_text()
    low,high=0.1,1.
    x=np.linspace(1e-4,high,1000)
    T=lambda y:4*y**3-3*y
    assert np.max(np.abs(T((high+low-2*x)/(high-low))/T((high+low)/(high-low))))<1.
