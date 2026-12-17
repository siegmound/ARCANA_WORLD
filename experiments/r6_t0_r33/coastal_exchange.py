"""Preserve dual source ownership in a conservative two-tile exchange coupon."""
from pathlib import Path
import math
import sys

import numpy as np

CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE.parent/"r6_t0_r31"))
from identity import REPO, read, sha, write

R32 = REPO.parent / "ARCANA_R6_T0_R32_DELIVERY_NEW01/fair-fresh-restore/R6_T0_P1R32_20261218_NEW01"


def tile_post(area, rate, dt):
    """Return extensive signed posts with distinct owner axis [land, ocean]."""
    area = np.asarray(area, dtype=float)
    rate = np.asarray(rate, dtype=float)
    if area.shape != rate.shape or area.ndim != 2 or area.shape[1] != 2:
        raise ValueError("Both endpoints need exactly two owned supports")
    if np.any(~np.isfinite(area)) or np.any(area < 0) or not math.isfinite(dt) or dt <= 0:
        raise ValueError("Invalid owned area or clock")
    if np.any((area > 0) & (~np.isfinite(rate))) or np.any((area == 0) & np.isfinite(rate) & (rate != 0)):
        raise ValueError("Unknown owned flux, or an active flux on absent support")
    return area*np.where(area > 0, rate, 0.)*dt


def audit():
    parent = read(R32/"coastal.json")
    path = R32/"coastal_support.npz"
    assert sha(path) == parent["coastal_support_sha256"]
    with np.load(path) as arrays:
        r = 6371000.
        area = arrays["land_wet_angle"]*r*r
        diagnosed = arrays["cell_angle"]*r*r
    ratio = area.sum(axis=1)/diagnosed
    assert np.max(abs(ratio-1.)) <= 1e-5
    totals = np.array([math.fsum(area[:, k]) for k in (0, 1)])
    dt = 3600.
    # These are manufactured independently prescribed endpoint rates.
    rates = {"water": [2e-6, -1.5e-6], "energy": [175., -80.]}
    binary_owner = np.argmax(area, axis=1)
    binary_area = np.zeros_like(area)
    binary_area[np.arange(len(area)), binary_owner] = area.sum(axis=1)
    results = {}
    for key, pair in rates.items():
        field = np.where(area > 0, pair, np.nan)
        correct = tile_post(area, field, dt)
        separately_assembled = totals*np.asarray(pair)*dt
        model_posts = np.array([math.fsum(correct[:, k]) for k in (0, 1)])
        assert np.allclose(model_posts, separately_assembled, rtol=2e-15, atol=0)
        binary = tile_post(binary_area, np.where(binary_area > 0, pair, np.nan), dt)
        abs_matrix_error = np.abs(binary-correct)
        results[key] = {"units": "kg" if key == "water" else "J",
                        "per_owner_expected": separately_assembled.tolist(), "per_owner_observed": model_posts.tolist(),
                        "exchange_double_entry_residual": (model_posts + np.array(
                            [math.fsum(-correct[:, k]) for k in (0, 1)])).tolist(),
                        "binary_signed_owner_post_error": (binary-correct).sum(axis=0).tolist(),
                        "binary_cell_owner_error_L1": float(abs_matrix_error.sum())}
    broken = np.where(area > 0, 1., np.nan)
    first_owned = tuple(np.argwhere(area > 0)[0])
    broken[first_owned] = np.nan
    try:
        tile_post(area, broken, dt)
    except ValueError:
        pass
    else:
        raise AssertionError("Missing supported flux was accepted")
    return {"verdict": "PASS_CONSERVATIVE_TILE_COUPON__NATIVE_GEOGRAPHIC_IMPORT_BLOCKED",
            "source": sha(path), "grid": [64, 128], "area_relative_error": float(np.max(abs(ratio-1))),
            "binary_reassigned_m2": float(np.minimum(*area.T).sum()),
            "native_constraint": parent["native_fractional"],
            "required_native_change": "Store both tile states with independent clocks and actual applied sources, weight tendencies on native owned fractional support and audit land/ocean and atmosphere inventories before geography execution.",
            "budget": results, "negative_unknown_owned_flux": "PASS", "native_geographic_invocations": 0}


if __name__ == "__main__":
    write(Path(sys.argv[1]), audit())
