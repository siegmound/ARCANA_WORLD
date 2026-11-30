"""Verify R15 evidence with archived files and the existing HistoryStore reader."""
import json
import math
from pathlib import Path
import sys

from terrain_slice import verify_store
from hierarchy import certify, matrix

HERE=Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_text())


def verify(root):
    proposal=load(HERE.parent/"r6_t0_r14/g49_equivalence_proposed.json")
    assert not proposal["applied_to_gate"] and proposal["historical"]["threshold"]==1e-10
    threshold=proposal["quadrature"]["maximum_normalized_order_20_to_24_change"]
    reports=load(root/"rank_postflight_final.json")
    for n,faces in ((62,54),(496,216)):
        row=load(root/f"quadrature/mesh{n}.json")
        assert [(x["order"],x["cells"],x["faces"]) for x in row["cases"]]==[(k,n,faces) for k in (16,20,24)]
        assert row["convergence"]["20_24"]["max_normalized"]<=threshold and not row["proposal_active"]
        ranks=reports[str(n)]["ranks"]
        assert [x["rank"] for x in ranks]==[1,2,4,8] and row["identical_g49_ranks"]
        assert all(x["mechanics_pass"] and x["frozen_residual"]<=1e-10 for x in ranks)
        assert all(x["historical_S5_pass"]==(n==62) for x in ranks)
        assert all(x["same_operator"]["original_velocity"]<=1e-10 for x in ranks)
    failed=matrix(root/"gamg/bounded_exact.probe.A1")
    assert failed.diagonal().min()<=0. and not list((root/"gamg").glob("*.solve.state"))
    three=root/"gamg_three"
    status=load(three/"bounded_exact.solve.json")
    assert status["iterations"]==650 and status["relative_original_residual"]>1e-10
    assert not list(three.glob("bounded_pressure*")) and not list(three.glob("bounded_rational*"))
    cert=certify(three)
    assert cert["sample_action"]>0. and len(cert["levels"])==3
    data=load(root/"slice_bound/slice.json")
    assert verify_store(root/"slice_bound/history",data["cells"],data["states"])==data["query_ids"]
    assert data["exchange"]["height"]["mask"]==["KNOWN","KNOWN","UNKNOWN"] and len(data["negative"])==4
    assert data["negative"]["provider"]=="PROVIDER_NOT_BOUND"
    g=load(root/"gsw.json")
    assert len(g["cases"])==6 and g["scalar_normalized_TEOS_PASS"] and g["physical_ocean_thermal_profile"] is None
    assert all(math.isfinite(x["compressible"]["integrated_enthalpy_J"]) and x["mass_mismatch_fraction"]>0. for x in g["cases"])
    a=load(root/"runtime_inventory_final.json")
    assert a["ASPECT"]["native_runs"]==0 and a["thermo"]["M01_runs"]==0
    print("R15_VERIFIED 8 rank configurations 3 SOURCE cells 6 GSW cases")


if __name__=="__main__":
    verify(Path(sys.argv[1]))
