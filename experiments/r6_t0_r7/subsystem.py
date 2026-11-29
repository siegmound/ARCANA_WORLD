"""Intensive local candidate and verified HistoryStore publication."""
from pathlib import Path
import sys
import json
import math

from admission import digest, load, state_digest
from r7_science import Executor, heat_w

HERE = Path(__file__).resolve().parent
PIN = load(HERE/"subsystem_pin.json")

def checked_parent(root, name):
    manifest = root/"MANIFEST.json"
    if digest(manifest)!=PIN["G43_manifest_sha256"]:
        raise ValueError("G43_MANIFEST")
    path=root/name
    if digest(path)!=load(manifest)["files"][name]:
        raise ValueError("G43_PAYLOAD")
    return load(path)

def solve_stock(bulk, withdrawals):
    """Explicit conservation ledger: define tracked inventory before partition."""
    balance = {}
    for element,v in bulk.items():
        values = [row.get(element) for row in withdrawals.values()]
        if (v is None or any(x is None for x in values)):
            balance[element]=None
            continue
        if not all(math.isfinite(x) and x>=0 for x in [v,*values]):
            raise ValueError("INVALID_STOCK")
        balance[element] = v-math.fsum(values)
        if balance[element]<-1e-10:
            raise ValueError("NEGATIVE_RESERVOIR")
    return balance

def source_rates():
    stock = PIN["radioactive_analogue"]
    e = stock["natural_element_bulk_silicate"]
    v = stock["isotope_mass_share_diagnostic"]
    parents = {"K40":("K_ppm",1e-6),"Th232":("Th_ppb",1e-9),
               "U235":("U_ppb",1e-9),"U238":("U_ppb",1e-9)}
    stocks = {isotope:[x*scale*v[isotope] for x in e[key]]
              for isotope,(key,scale) in parents.items()}
    return dict(analogue_isotope_kg_per_kg=stocks,
                watts_per_kg_bounds=[math.fsum(heat_w(k,val[i],0) for k,val in stocks.items())
                                     for i in (0,1)],arcana_inventory_kg=None,
                shared_U_bound_correlation="both U isotopes derive from the same element stock interval")

def run(out, g43, bm):
    out.mkdir()
    sys.path.insert(0,str(bm))
    from burnman.minerals import SLB_2011
    from history import Coordinator, prepare
    material = SLB_2011.forsterite()
    coupons = []
    for t in PIN["temperature_K"]:
        p = PIN["pressure_absolute_pa"]
        material.set_state(p,t)
        coupons.append(dict(pressure_pa=p,temperature_k=t,density_kg_m3=material.density,
                            specific_enthalpy_j_kg=material.molar_enthalpy/material.molar_mass,
                            heat_capacity_j_kg_k=material.molar_heat_capacity_p/material.molar_mass,
                            phase="forsterite endmember constrained solid",
                            elements_kg_per_kg={x:v for x,v in zip(("Mg","Si","O"),
                                                  (2*24.305,28.0855,4*15.9994))}))
        c = coupons[-1]["elements_kg_per_kg"]
        total = math.fsum(c.values())
        coupons[-1]["elements_kg_per_kg"] = {name:val/total for name,val in c.items()}
    source = checked_parent(g43,"MANTLE_INITIALIZER_CONTRACT.json")
    authority = dict(g43_manifest=PIN["G43_manifest_sha256"], source_geometry=source["geometry"],
                     D12=source["D12"], pressure_absolute_authority=None,
                     heat_flux_owner=None, phase_fusion_authority=None)
    unknowns = dict(core=None,mantle=None,crust=None,surface=None,volatiles=None,
                    isotopes=None,redox=None)
    dossier = dict(case=PIN["candidate"],coupons=coupons,admitted=False,g43=authority,
                   arcana_inventories=unknowns,radiogenic=source_rates(),
                   interface=dict(normal=None,area_m2=None,thermal_resistance=None,
                                  enthalpy_flux_w=None,component_flux_kg_s=None,
                                  later_energy_balance="dH_i/dt = owned sources - outward power - signed interface power"),
                   archive_semantics="stored_exact",physical_resolution="missing_resolution",
                   provenance=["SLB2011", "10.1029/2005JB004223","10.1002/2017GC006997"],
                   native_checkpoint=None,canonical_epoch=None)
    state = state_digest(dossier)
    payload = out/"candidate.json"
    payload.write_text(json.dumps(dossier,indent=2,allow_nan=False)+"\n")
    store = Coordinator(out/"history")
    try:
        with Executor(prepare,4,4,seconds=60) as ex:
            store.ingest(ex,[(state,out,dict(parents=[],files={payload.name:{"sha":digest(payload)}},
                    domain="STATIC_LOCAL_OLIVINE_CANDIDATE",semantics="stored_exact",canonical_epoch=None,
                    time=None,bbox=None,anchor=None,mask="UNBOUND",uncertainty=None,
                    native_checkpoint=None))],"zlib6")
        store.restore(state,out/"restored")
        assert digest(out/"restored"/payload.name)==digest(payload)
        result = dict(state_sha256=state,payload_sha256=digest(payload),exact_restore=True,admitted=False)
        (out/"receipt.json").write_text(json.dumps(result,indent=2)+"\n")
    finally:
        store.db.close()

if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
