import json
import math

import pytest

from admission import (CONTRACT, ORIGINAL, digest, preflight, ratified,
                       state_digest, verify_certificate)
from r7_science import olivine
from radial_guard import G, GuardedEOS, launch, postflight
from subsystem import solve_stock, source_rates

POINT = dict(p_pa=2e9,t_k=1573.,composition_id="olivine_HK03_comparison")
DOMAIN = dict(p_pa=[1e9,2e9],t_k=[1473.,1573.],composition_ids=[POINT["composition_id"]])

def state(contract=ORIGINAL):
    payload=dict(support_id="s",dependencies={"EOS":"exact"})
    return dict(**payload,payload=payload,contract_sha256=digest(contract),
                state_id=state_digest(payload))

def test_exact_approval_does_not_release_solver(tmp_path):
    assert ratified()
    original=ORIGINAL.read_text()
    assert json.loads(original)["approval"] is None
    receipt=launch(tmp_path,state(),[POINT])
    assert receipt["radial_calls"]==0 and not receipt["preflight_pass"]
    assert "AUTHOR_APPROVAL" not in receipt["blockers"]
    assert len(receipt["blockers"])==8

def test_manifest_state_scope_and_payload(tmp_path):
    data=tmp_path/"bundle"
    data.mkdir()
    member=data/"sample"
    member.write_text("checked")
    manifest=data/"manifest.json"
    manifest.write_text(json.dumps(dict(files={member.name:digest(member)})))
    identity=state(CONTRACT)
    cert=tmp_path/"cert.json"
    value=dict(state_id=identity["state_id"],support_id="s",gate="EOS_GATE",status="PASS",
               contract_sha256=identity["contract_sha256"],manifest="bundle/manifest.json",
               manifest_sha256=digest(manifest),domain=DOMAIN,dependencies={"EOS":"exact"})
    cert.write_text(json.dumps(value))
    record=dict(path=cert.name,sha256=digest(cert))
    assert verify_certificate(tmp_path,record,"EOS_GATE",identity,[POINT])==value
    with pytest.raises(ValueError,match="STATE_DOMAIN"):
        verify_certificate(tmp_path,record,"EOS_GATE",identity,[dict(POINT,p_pa=3e9)])
    with pytest.raises(ValueError,match="DEPENDENCIES"):
        verify_certificate(tmp_path,record,"EOS_GATE",dict(identity,dependencies={"EOS":"other"}),[POINT])
    member.write_text("modified")
    with pytest.raises(ValueError,match="MANIFEST_INVENTORY"):
        verify_certificate(tmp_path,record,"EOS_GATE",identity,[POINT])
    assert preflight("T0-M",tmp_path,dict(identity,state_id="other"),[POINT])["blockers"]["STATE_PAYLOAD"]

def test_guard_rejects_before_evaluating_eos_and_counts_budget():
    calls=[]
    eos=GuardedEOS(lambda **p:(calls.append(p) or dict(rho=3300.,cp=1200.,kt=1e11)),
                   DOMAIN,dict(remaining=1,deadline=math.inf))
    with pytest.raises(ValueError,match="OUTSIDE"):
        eos(**dict(POINT,t_k=1800))
    assert calls==[]
    assert eos(**POINT)["rho"]==3300.
    with pytest.raises(ValueError,match="BUDGET"):
        eos(**POINT)

def test_constructed_postflight_detects_wrong_shell_pressure():
    rho,R,p_s=3200.,2e6,1e5
    grav=4*math.pi*G*rho/3
    pressure=lambda r:p_s+rho*grav*(R**2-r*r)/2
    def shells(n):
        return [dict(r_outer_m=R*(i+1)/n,rho_kg_m3=rho,p_inner_pa=pressure(R*i/n),
                     p_outer_pa=pressure(R*(i+1)/n)) for i in range(n)]
    targets=dict(g_m_s2=grav*R,radius_m=R,mass_kg=4*math.pi*rho*R**3/3,surface_pressure_pa=p_s)
    a,b=shells(10),shells(20)
    r=postflight(a,b,targets,{})
    assert r["pass_diagnostics"] and len(r["missing_independent_evidence"])==5
    b[5]["p_inner_pa"]*=1.1
    assert not postflight(a,b,targets,{})["pass_diagnostics"]

def test_lab_creep_material_and_inventory_accounting():
    a=olivine(50e6,2e9,1573,.001,0,POINT["composition_id"])
    b=olivine(50e6,2e9,1573,.0005,0,POINT["composition_id"])
    assert b["rates_s_inverse"]["dry_diff"]==pytest.approx(8*a["rates_s_inverse"]["dry_diff"])
    assert b["scalar_secant_Pa_s"]<a["scalar_secant_Pa_s"]
    with pytest.raises(ValueError,match="DOMAIN"):
        olivine(50e6,2e9,1573,.001,1000,"unbound lithology")
    assert solve_stock({"O":2.,"H":None},{"ocean":{"O":1.,"H":1.}})=={"O":1.,"H":None}
    with pytest.raises(ValueError,match="NEGATIVE"):
        solve_stock({"O":1.},{"ocean":{"O":2.}})
    low,high=source_rates()["watts_per_kg_bounds"]
    assert 0<low<high
