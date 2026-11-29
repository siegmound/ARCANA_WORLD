import pytest

from ensemble import charge
from physics import map_inventory, ATOMS
from gravity import checked


def test_teos_weighted_charge():
    out=charge()
    assert out["mole_fraction_count"]==10_000_000
    assert out["exact_weighted_TEOS_mole_equivalents"]==0
    assert abs(out["mol_charge_per_kg_dry_salts"])<out["rounded_input_species_mass_roundoff"]


def test_gravity_attestation_fails_closed_on_wrong_hash(tmp_path):
    bad=tmp_path/"source"
    bad.write_text("synthetic")
    with pytest.raises(ValueError,match="IDENTITY"):
        checked(bad,"0"*64)


def test_eos_consumes_no_unassigned_inventory():
    masses={e:ATOMS[e]*1e-3 for e in ("Mg","Fe","Si","Al","Ca","Na")}
    masses.update(O=.3,H=.01,U=.002)
    core={e:0. for e in ("Fe","Ni","Si","O","S","C","H")}
    core.update(Fe=.9,Pb=.1)
    result=map_inventory({"allocation_kg_per_kg":{"mantle":masses,"core":core}})
    assert result["exact_inventory_reconstruction"]
    assert result["mantle_sidecar_kg_kg"]["H"]==.01
    assert result["core_sidecar_kg_kg"]=={"Pb":.1}
    masses["O"]=0
    with pytest.raises(ValueError,match="FERROUS_REDUCTION"):
        map_inventory({"allocation_kg_per_kg":{"mantle":masses,"core":{}}})
