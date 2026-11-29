"""Cross-check new conditioned witnesses against compatible sealed R11 marginals."""
import json
import math
from pathlib import Path
import sys

from ensemble import charge
from gravity import load, PIN, sealed


def check(out,ensemble,r11):
    data=load(ensemble)
    path=sealed(r11,"marginals.json",PIN["R11_manifest"])
    results=load(path)
    nominal=[x for x in results if x["id"][:3]==["nominal","core",None]]
    lo,hi=[row["result"]["reservoir_mass_kg_kg"]["core"] for row in nominal]
    checks=[]
    for case in data["rows"]:
        row=case["result"]
        if not row["feasible"]:
            raise ValueError("R12_EXPECTED_FEASIBILITY")
        if case["family"]=="nominal":
            core=row["reservoir_mass_kg_kg"]["core"]
            if not lo-1e-10<=core<=hi+1e-10:
                raise ValueError("SEALED_R11_NOMINAL_CORE_MARGINAL")
            checks.append({"variant":case["variant"],"R11_nominal_compatible":True,"core_mass_fraction":core})
        isotope=row["isotope_kg_kg"]
        for owner,stocks in isotope.items():
            u=row["allocation_kg_per_kg"][owner]["U"]
            if stocks["U235"]+stocks["U238"]>u and not math.isclose(stocks["U235"]+stocks["U238"],u,rel_tol=1e-12):
                raise ValueError("URANIUM_DOUBLE_COUNT")
    independent=charge()
    if independent!=data["teos_charge"]:
        raise ValueError("RECONCILED_TEOS_CHARGE")
    out.write_text(json.dumps(dict(nominal_R11_marginal=[lo,hi],matches=checks,scope="exact match to R11 nominal, 0 m, 0.01 ferric, standard salt and density side 0",
                       other_cases_excluded_from_projection_comparison=True,TEOS=independent),indent=2)+"\n")


if __name__=="__main__":
    check(*(Path(x) for x in sys.argv[1:]))
