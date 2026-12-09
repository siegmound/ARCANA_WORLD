"""Reconcile archived later-reference and direct T0 isotope paths without fitting."""
import json
import math
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import checked, digest, load, sealed

R14="aadf3bb797d4ef9af72685f0bbbdcffd8fada4e737e6c68db11362c36bd3b8a8"
R14_ISOTOPE="5b5d3ad5b8c4d65debbcfde6eed2b0b68da6b4b86ad28d278e6273c3c3e02dd0"
R19="5c8a0b805d523430bc96e381f5e55d549a98cf81f60713fba4cd9509ac61b297"
R16="649fb382d8d37f60a156091a1da2b5a055241e2c6a5fd0881c1c7ae7c68fe235"
R13="470d3aadad2d7d3282dbdce28978885b243bb6963074d2dff23960ac44f73f8d"
PIN=load(HERE.parent/"r6_t0_r14/isotope_contract.json")


def check(lhs,rhs):
    if not math.isclose(lhs,rhs,rel_tol=PIN["tolerance"],abs_tol=1e-14):
        raise ValueError(f"R14_FIXED_STOCK:{lhs}:{rhs}")


def run(r12,r13,r14,r16,r19):
    source12=sealed(r12,"ensemble_retry/ensemble.json",PIN["R12_manifest"])
    source14=sealed(r14,"isotope.json",R14)
    checked(source14,R14_ISOTOPE)
    source13=sealed(r13,"resume/static_final/static_audit.json",R13)
    source16=sealed(r16,"bindings_final/gsw/result.json",R16)
    source19=sealed(r19,"T0_final.json",R19)
    old=load(source19)
    data14=load(source14)
    if data14["admitted"] or data14["physical_elapsed_seconds"]:
        raise ValueError("R14_SCOPE")
    outcomes=[]
    prev={row["case"]:row for row in old["cases"]}
    ocean={row["case"]:row for row in load(source16)["cases"]}
    r13owners=load(source13)["radiogenic"]
    rows={f'{v["family"]}_{v["variant"]}':v["result"] for v in load(source12)["rows"]}
    radius=load(sealed(r12,"gravity_certificate.json",PIN["R12_manifest"]))
    mass=radius["derived_mass_total_kg"]
    check(mass,data14["total_mass_kg"])
    for direct in data14["candidates"]:
        key="_".join(direct["case"])
        frozen=rows[key]
        old_case=prev[key]
        ocean_case=ocean[key]
        if (direct["geography"]!=frozen["conditioned_against_R11"] or not frozen["feasible"] or
            direct["T0_joint_element_and_parent_balance"]!="PASS_CANDIDATE" or
            set(direct["owners"])!=set(frozen["allocation_kg_per_kg"]) or
            set(direct["owner_mass_kg"])!=set(direct["owners"])):
            raise ValueError("R14_SOURCE_OWNER_OR_GEOGRAPHY")
        check(ocean_case["liquid_water_kg"],old_case["water_kg"])
        check(ocean_case["solutes_kg"],old_case["solutes_kg"])
        check(ocean_case["liquid_water_kg"],frozen["water_kg_kg"]*mass)
        check(ocean_case["solutes_kg"],frozen["solutes_kg_kg"]*mass)
        heat_by_owner={}
        for owner, ledger in direct["owners"].items():
            elements=ledger["T0_element_kg"]
            stocks=frozen["allocation_kg_per_kg"][owner]
            if set(elements)!=set(stocks):
                raise ValueError("R14_ELEMENT_SET")
            for name in elements:
                check(elements[name],stocks[name]*mass)
            check(math.fsum(elements.values()),direct["owner_mass_kg"][owner])
            check(direct["owner_mass_kg"][owner],frozen["reservoir_mass_kg_kg"][owner]*mass)
            for element, priors in PIN["atom_fraction_nominal_delta"].items():
                isotopes=ledger["subdivision_kg"]
                check(math.fsum(isotopes[k] for k in priors),elements[element])
                count={k:isotopes[k]/PIN["atomic_mass_u"][k] for k in priors}
                tot=math.fsum(count.values())
                if tot:
                    for k,(nominal,halfwidth) in priors.items():
                        if abs(count[k]/tot-nominal)>halfwidth+PIN["tolerance"]:
                            raise ValueError("R14_ISOTOPE_PRIOR")
            parent=ledger["parent_diagnostics"]
            heat=0.
            for k, row in parent.items():
                check(row["parent_kg"],ledger["subdivision_kg"][k])
                if k in {"U234","Th230"}:
                    if row["energy_heat_W_at_T0"] is not None:
                        raise ValueError("R14_CHAIN_DOUBLE_COUNT")
                else:
                    heat+=row["energy_heat_W_at_T0"]
            heat_by_owner[owner]=heat
            for name,daughter in ledger["native_T0_daughters"].items():
                if daughter["stock_kg"] is not None:
                    raise ValueError("R14_DAUGHTER_AUTHORITY")
                element=name.rstrip("0123456789")
                if element in elements:
                    check(daughter["interval_kg"][0],0.)
                    check(daughter["interval_kg"][1],elements[element])
                elif daughter["interval_kg"] is not None:
                    raise ValueError("R14_DAUGHTER_INTERVAL")
        check(math.fsum(direct["owner_mass_kg"].values()),mass)
        later=r13owners[key]
        if later["joint_T0_element_and_parent_budget_pass"] or old_case["joint_T0_element_and_parent_stock_pass"]:
            raise ValueError("R13_NEGATIVE_LOST")
        gaps={}
        for element in ("U","Th"):
            demand=math.fsum(v["parent_initial_kg"].get(element,0.) for v in later["owners"].values())
            stock=math.fsum(v["T0_element_kg"][element] for v in direct["owners"].values())
            fraction=(demand-stock)/stock
            check(fraction,old_case["global_budget"][element]["relative_gap"])
            gaps[element]=dict(excess_fraction=fraction,excess_kg=demand-stock)
        later_heat={owner:math.fsum(n["power_W"] for n in values["nuclides"].values())
                    for owner,values in later["owners"].items()}
        outcomes.append(dict(case=key,R13_R19=dict(verdict="FAIL",global_excess=gaps,diagnostic_power_W=later_heat),
            direct_T0=dict(verdict="PASS_CANDIDATE_FIXED_STOCK",owners=direct["owner_mass_kg"],heat_W_by_owner=heat_by_owner,
                           total_heat_W=math.fsum(heat_by_owner.values()),daughter_stocks="UNKNOWN",
                           chain_disequilibrium="UNKNOWN",retention_and_transport="UNKNOWN")))
    if len(outcomes)!=6 or set(prev)!={v["case"] for v in outcomes}:
        raise ValueError("R20_CASE_COVERAGE")
    return dict(cases=outcomes,identity={p.name:digest(p) for p in (source12,source13,source14,source16,source19)},
        R14_manifest=R14,R14_evidence_commit="9c2619809da8cf8dd10c2378bde32deeb31ee5a1",
        preferred="DIRECT_R14_CANDIDATE_ONLY", prior="CIAAW modern terrestrial analogue at T0 candidate. Neither measurement of ARCANA nor exhaustive uncertainty.",
        thermal={"PRE_terms":"R12 G43/PRE thermal coupons use timing- and owner-specific heat sources tied to the R13/R12 backdated scenario.",
                 "allowed_rule":"Alternative source-power ledger per owner. A future PRE solve would need an adjudicated replacement and spatial deposition law, with surface, CMB and PRE derived fluxes audited separately.",
                 "addition_allowed":False,"U238":"Effective chain heat includes intermediate contribution; no extra U234/Th230 heat.",
                 "absolute_T0_heat_authority":"UNKNOWN"},
        refits=0, admitted=False, physical_elapsed_seconds=0, T0_R_D_verified=1)


if __name__=="__main__":
    out,*paths=map(Path,sys.argv[1:])
    report=run(*paths)
    with out.open("x") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write("\n")
