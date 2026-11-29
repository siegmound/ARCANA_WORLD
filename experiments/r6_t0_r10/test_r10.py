import json
from pathlib import Path

import pytest

from dossier import PIN, decay, sealed
from wei import fit


def test_nuclear_branches_and_unit_scaling():
    cold = {"K40":{"decay_parent_kg_scaled":.1, "factor":1.1,
                   "reconstructed_parent":1.1, "today":1.0}}
    one = decay(cold, 1.)["K40"]
    two = decay(cold, 2.)["K40"]
    products = one["product_atoms_and_mass"]
    assert products["Ca40"]["atoms"] / sum(v["atoms"] for v in products.values()) == pytest.approx(PIN["K40_to_Ca40_fraction"])
    assert two["heat_J_across_210Ma"] == pytest.approx(2*one["heat_J_across_210Ma"])
    assert one["transported_daughter_kg"] is None


def test_wei_figure1_is_not_a_fit_anchor():
    pin = json.loads((Path(__file__).parents[1]/"r6_t0_r9/core_pin.json").read_text())
    phases = pin["mixing_enthalpy_coefficients_meV_atom"]
    assert fit(phases["hcp"],.1) == pytest.approx(15.882255648)
    assert fit(phases["bcc"],.1) == pytest.approx(-8.869755337)
    assert fit(phases["liquid"],0) == 0.


def test_source_manifest_fails_closed(tmp_path):
    (tmp_path/"MANIFEST.json").write_text("{}")
    with pytest.raises(ValueError, match="MANIFEST_IDENTITY"):
        sealed(tmp_path,"x","wrong")
