from r6env import Path,save
from base import parent,sha
import json
import sys

M={"Al":26.9815385,"Ca":40.078,"Fe":55.845,"Mg":24.305,"Na":22.989769,
   "Si":28.0855,"O":15.9994}
O_PER={"Al":1.5,"Mg":1.,"Ca":1.,"Fe":1.,"Na":.5,"Si":2.}


def candidates():
    src=parent("P1R2_COMPLETE")
    data=src/"INVENTORY_COMPARISON.json"
    expected=json.loads((src/"MANIFEST.json").read_text())["files"][data.name]
    if sha(data)!=expected:
        raise ValueError("INVENTORY_AUTHORITY")
    out=[]
    for row in json.loads(data.read_text())["fixed_planet_inventory"]:
        bulk=row["bulk"]
        m=row["core_fraction"]
        silicate={k:(1-m)*x for k,x in row["residual_mantle"].items()}
        core={k:bulk[k]-silicate[k] for k in bulk}
        balance=max(abs(bulk[k]-core[k]-silicate[k]) for k in bulk)
        demand=sum(O_PER[e]*silicate[e]/M[e]*M["O"] for e in O_PER)
        out.append(dict(alternative=row["alternative"],normalized_bulk=bulk,
            metal_mass_prior=m,core=core,undivided_silicate=silicate,
            crust=None,surface=None,isotopes=None,volatiles=None,source_exact=expected,
            balance=balance,nonnegative=min([*core.values(),*silicate.values()])>=-1e-12,
            O_remaining_after_FeII_six_oxide_kg_per_kg_bulk=silicate["O"]-demand,
            metal_containing_O_prior_kg_per_kg_bulk=core["O"],
            scope="inherited benchmark and source-calibrated alternatives on provisional stock, not physically admitted"))
    return out



if __name__=="__main__":
    save(Path(sys.argv[1]),dict(inventories=candidates(),separate_crust_surface_authority=False,
                               local_phase_partition="provider-dependent",
                               later_reservoir_exchange=None,planet_history_advanced=False))
