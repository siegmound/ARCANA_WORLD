"""Conservative tracked-stock screens and explicit blocked inventory extensions."""
import itertools
import json
from pathlib import Path
import sys

from admission import load
import r7_science  # loads the preceding sealed provider modules
from inventory import M, O_PER, candidates
from pmelts_run import weights_to_elements, ELEMENTS
from subsystem import solve_stock, source_rates

PIN=load(Path(__file__).with_name("inventory_pin.json"))

def run(dest):
    oxides=PIN["continental_crust_oxide_wt_pct"]
    crust_composition=dict(zip(ELEMENTS,weights_to_elements(oxides)/100,strict=True))
    remainder=1-sum(crust_composition.values())
    rows=[]
    for old in candidates():
        if not old["nonnegative"]:
            continue
        bulk=old["normalized_bulk"]
        # R6 explicitly allowed 1e-12 representation noise. Record each adjustment.
        if min(old["core"].values()) < -1e-12:
            raise ValueError("PARENT_STOCK_OUTSIDE_ROUNDOFF")
        roundoff={e:v for e,v in old["core"].items() if v<0}
        core={e:max(0.,v) for e,v in old["core"].items()}
        grid=itertools.product(PIN["withdrawal_silicate_mass_fractions"],PIN["redox_test"]["ferric_fraction"])
        for crust_fraction,x3 in grid:
            crust={e:crust_fraction*(1-old["metal_mass_prior"])*crust_composition.get(e,0.) for e in bulk}
            mantle=solve_stock(bulk,dict(core=core,crust=crust))
            balance=max(abs(bulk[e]-crust[e]-core[e]-mantle[e]) for e in bulk)
            all_ferrous=sum(O_PER[e]*mantle[e]/M[e]*M["O"] for e in O_PER)
            required=all_ferrous+.5*x3*mantle["Fe"]/M["Fe"]*M["O"]
            rows.append(dict(alt=old["alternative"],prior=old["metal_mass_prior"],
                             crust_priors_silicate=crust_fraction,nominal_oxide_coverage=1-remainder,
                             ferric_fraction=x3,core=core,roundoff_input=roundoff,crust_major_only=crust,
                             mantle_remainder_including_unallocated_crust_and_surface=mantle,
                             tracked_conservation=balance,
                             mantle_O_residual_with_ferric_demand=mantle["O"]-required))
    water=[dict(water_mass_trial=x,minimum_bulk_H=x*(2*1.00794)/(2*1.00794+15.9994),
                oxygen_transfer=x*15.9994/(2*1.00794+15.9994),existing_H_stock=None)
           for x in PIN["surface_water_mass_fraction_trials_global"]]
    assert len(rows)<=PIN["max_inventory_rows"] and max(r["tracked_conservation"] for r in rows)<=PIN["tolerance_relative"]
    with dest.open("x") as doc:
        json.dump(dict(rows=rows,surface_requirements=water,unrepresented_crust_fraction=remainder,
                       radiogenic=source_rates(),arcana_surface_and_volatiles_admitted=False,
                       candidate_inventory_complete=False),doc,indent=2,allow_nan=False)
        doc.write("\n")

if __name__=="__main__":
    run(Path(sys.argv[1]))
