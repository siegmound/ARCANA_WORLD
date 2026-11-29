"""Candidate stock reassignment. Element and isotope ledgers remain separate."""
from pathlib import Path
import copy
import json
import math
import sys

from layers import digest
HERE=Path(__file__).resolve().parent
PIN=json.loads((HERE/"pin.json").read_text())
TRACE=json.loads((HERE/"trace_pin.json").read_text())
AW={"H":1.00794,"O":15.9994,"C":12.0107,"N":14.0067,"Na":22.98976928,
    "Cl":35.453,"Ca":40.078,"S":32.065,"Fe":55.845}

def move(rows,a,b,e,m):
    if m<0 or not math.isfinite(m) or rows[a][e]<m:
        raise ValueError("STOCK_DEBIT:"+a+"/"+e)
    rows[a][e]-=m;rows[b][e]+=m

def isotope_age(stocks):
    iso=PIN["isotope_half_life_years"]
    result={}
    for owner,elements in stocks.items():
        for name,stock in elements.items():
            factor=math.exp2(PIN["t0_age_years"]/iso[name])
            result.setdefault(owner,{})[name]=dict(today=stock,reconstructed_parent=stock*factor,
                    decay_parent_kg_scaled=stock*(factor-1.),factor=factor)
    return result

def alternative(old,scenario,pct,carbon):
    rows=copy.deepcopy(old["allocation_kg_per_kg"])
    salt=PIN["salinity_mass_fraction"]*old["water_kg_per_kg"]/(1-PIN["salinity_mass_fraction"])
    brine=pct*salt
    converted={}
    try:
        for e in ("Na","Cl"):
            needed=brine*AW[e]/(AW["Na"]+AW["Cl"])
            for donor in ("mantle","crust","core"):
                paid=min(rows[donor][e],needed)
                move(rows,donor,"hydrosphere",e,paid)
                needed-=paid
            if needed>1e-18: raise ValueError("SALT_SPECIES:"+e)
        # Only any alkalinity component that can be supported by the witness is admitted.
        c=rows["mantle"]["C"]
        available_o=old["oxygen_after_modelled_oxides_kg_per_kg"]["mantle"]
        if carbon=="carbonate":
            demand=2*AW["O"]/AW["C"]*c
            cal=AW["Ca"]/AW["C"]*c
            # CaO oxygen is already included in the R8 ledger.
            if available_o+1e-13<demand or cal>rows["mantle"]["Ca"]:
                raise ValueError("CARBONATE_SUPPORT")
            converted["carbonate_C"]=c
        else:
            converted["reduced_C_bookkeeping"]=c
        # FeS and nitrogen are bounds for speciation, not assigned equilibria.
        to_sulfide=rows["core"]["S"]*AW["Fe"]/AW["S"]
        if rows["core"]["Fe"]<to_sulfide:
            raise ValueError("SULFIDE_SUPPORT")
        converted.update(core_Fe_for_FeS=to_sulfide,atmospheric_N2_kg=rows["atmosphere"]["N"],
                         atmospheric_O2_kg=rows["atmosphere"]["O"],
                         ocean_water_kg=old["water_kg_per_kg"],ocean_NaCl_kg=brine)
    except ValueError as exc:
        return dict(passed=False,reason=str(exc))
    bulk=scenario["bulk_kg_per_kg"]
    error=max(abs(math.fsum(row[e] for row in rows.values())/v-1) for e,v in bulk.items())
    if error>1e-10:
        raise ValueError("ELEMENT_CONSERVATION")
    return dict(passed=True,relative=error,reservoirs=rows,reserved_argon_kg_kg=None,
                partially_bound_species=converted,unassigned_salts_kg_kg=salt-brine,
                unassigned=["non-NaCl ions including Br/I/F","nitrogen outside atmosphere","speciation and redox of core C/S",
                            "seawater alkalinity","non-atmospheric argon","actual phase equilibria"],
                conditional_isotopes_210_ma=isotope_age(old["conditional_isotope_kg_per_kg"]))

def run(parent,out):
    old=json.loads((parent/"stocks_final.json").read_text())
    manifest=json.loads((parent/"MANIFEST.json").read_text())
    if digest(parent/"stocks_final.json")!=manifest["files"]["stocks_final.json"]:
        raise ValueError("R8_STOCK_DIGEST")
    rows=[]
    for label,scenario in old["scenarios"].items():
        for f,stock in scenario["ferric"].items():
            if not stock["feasible"]: continue
            test=alternative(stock,scenario,PIN["salt_fraction_NaCl"][0],"graphite")
            comparison=alternative(stock,scenario,PIN["salt_fraction_NaCl"][1],"carbonate")
            for variant in (test,comparison):
                if variant["passed"]: variant["reserved_argon_kg_kg"]=old["reserved_Ar_in_atmosphere_kg_kg"]
            rows.append(dict(scenario=label,ferric=f,reduced_partial_brine=test,
                             carbonate_high_brine=comparison))
    if len(rows)!=8: raise ValueError("R8_CASES")
    result=dict(alternatives=rows,ratified_epoch_Ma=210.,
                isotope_epoch_scope="Earth analogue parent-only back-calculation. U235 and U238 share the original U budget. Daughters Pb/Ar and open-system chronology unbound, no normalized 210-Ma ARCANA stock admitted.",
                bulk_D=TRACE,source_stock=digest(parent/"stocks_final.json"),physical_admission=False)
    with out.open("x") as f: json.dump(result,f,indent=2,allow_nan=False); f.write("\n")
if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
