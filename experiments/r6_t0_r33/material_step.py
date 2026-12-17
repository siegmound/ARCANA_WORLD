"""Conservative moving material patch for the regional G4 contract.

The caller supplies tangential velocities, densities and energy observations.
This operator updates a closed radial-sector mesh with two material layers.
"""
from dataclasses import dataclass, fields
import math

import numpy as np


def array(values, shape):
    result = np.asarray(values, dtype=float)
    if result.shape != shape or not np.isfinite(result).all():
        raise ValueError(f"Expected finite array {shape}")
    return result


@dataclass(frozen=True)
class PatchState:
    clock_s: float
    vertices: tuple
    triangles: tuple
    node_ids: tuple
    element_ids: tuple
    reference_radius_m: float
    surface_radius_m: tuple
    material_ids: tuple
    mass_kg: tuple
    density_kg_m3: tuple
    temperature_K: tuple
    heat_capacity_J_kg_K: tuple
    cumulative_energy_J: tuple

    def snapshot(self):
        return {field.name: getattr(self, field.name) for field in fields(self)}

    @classmethod
    def from_snapshot(cls, data):
        vals = dict(data)
        for key in ("vertices", "triangles", "material_ids", "mass_kg", "density_kg_m3",
                    "temperature_K", "heat_capacity_J_kg_K"):
            vals[key] = tuple(tuple(a) for a in vals[key])
        for key in ("node_ids", "element_ids", "surface_radius_m", "cumulative_energy_J"):
            vals[key] = tuple(vals[key])
        state = cls(**vals)
        validate(state)
        return state


@dataclass(frozen=True)
class Energy:
    boundary_work_J: float
    body_work_J: float
    stored_mechanical_change_J: float
    mechanical_dissipation_J: float
    external_heat_J: float
    dissipation_converted_to_heat_J: float
    exported_dissipation_J: float


@dataclass(frozen=True)
class StepLimits:
    forcing_s: float
    constitutive_s: float
    geometry_s: float
    numerical_s: float
    event_s: float
    truncation_s: float
    authorized_s: float

    def dt(self):
        bounds = self.__dict__
        if any(v is None or math.isnan(v) or v <= 0 for v in bounds.values()):
            raise ValueError("A positive source-bound step limit is missing")
        if not math.isfinite(self.authorized_s):
            raise ValueError("The authorized experiment limit must be finite")
        return min(bounds.values())


def geometry(vertices, triangles):
    v = vertices[triangles]
    a, b, c = np.moveaxis(v, 1, 0)
    det = np.einsum("ij,ij->i", a, np.cross(b, c))
    denominator = 1 + np.einsum("ij,ij->i", a, b) + np.einsum("ij,ij->i", b, c) + np.einsum("ij,ij->i", c, a)
    if np.any(det <= 0) or np.any(denominator <= 0):
        raise ValueError("Invalid oriented minor spherical triangle")
    return 2 * np.arctan2(det, denominator), det


def safe_geometry_time(state, speed_upper_m_s, det_floor):
    vertices, triangles, _, _, _, _ = validate(state)
    _, det = geometry(vertices, triangles)
    speed = array(speed_upper_m_s, (len(vertices),))
    if not math.isfinite(det_floor) or det_floor <= 0 or np.any(det <= det_floor) or np.any(speed < 0):
        raise ValueError("Invalid orientation floor or speed envelope")
    # Determinant derivative of three unit vectors is bounded by the sum of
    # their angular speeds by multilinearity in the declared reference frame.
    rate = np.sum(speed[triangles], axis=1) /state.reference_radius_m
    return float(np.min(np.divide(det-det_floor, rate, out=np.full_like(det, np.inf), where=rate > 0)))


def validate(state):
    n = len(state.node_ids)
    m = len(state.element_ids)
    p = array(state.vertices, (n, 3))
    if not math.isfinite(state.clock_s) or state.clock_s < 0 or not np.allclose(
        np.linalg.norm(p, axis=1), 1.0, atol=4e-15, rtol=0
    ):
        raise ValueError("Expected a finite clock and unit spherical nodes")
    if len(set(state.node_ids)) != n or len(set(state.element_ids)) != m or not n or not m:
        raise ValueError("Nonunique or empty parent ownership")
    t = np.asarray(state.triangles)
    if t.shape != (m, 3) or not np.issubdtype(t.dtype, np.integer) or np.any(t < 0) or np.any(t >= n):
        raise ValueError("Invalid element incidence")
    if len({tuple(sorted(x)) for x in t}) != m or len(set(t.ravel())) != n:
        raise ValueError("Duplicate elements or unused nodes")
    for mat in state.material_ids:
        if len(mat) != 2 or not all(isinstance(value, str) and value for value in mat):
            raise ValueError("The two ordered material roles must be identified")
    if len(state.material_ids) != m:
        raise ValueError("Material coverage mismatch")
    if not math.isfinite(state.reference_radius_m) or state.reference_radius_m <= 0:
        raise ValueError("A positive kinematic reference radius is required")
    radii = array(state.surface_radius_m, (m,))
    stocks, density, temp, cp = [array(getattr(state, key), (m, 2)) for key in (
        "mass_kg", "density_kg_m3", "temperature_K", "heat_capacity_J_kg_K")]
    if any(np.any(a <= 0) for a in (radii, stocks, density, temp, cp)):
        raise ValueError("Nonpositive physical state")
    array(state.cumulative_energy_J, (len(fields(Energy)),))
    geometry(p, t)
    return p, t, radii, stocks, temp, cp


def measure(state):
    xyz, tri, r, mass, _, _ = validate(state)
    solid_angle, determinant = geometry(xyz, tri)
    volumes = mass / np.asarray(state.density_kg_m3)
    # Exact radial-sector volume for each layer, common solid angle from
    # its three moved nodes. Stable difference of consecutive radii.
    top = r.copy()
    thickness = []
    geometry_volumes = []
    for layer in volumes.T:
        extent = 3*layer/(solid_angle*top**3)
        if np.any(extent >= 1) or np.any(extent <= 0):
            raise ValueError("Radial shell layers exhaust the physical volume")
        delta = -top*np.expm1(np.log1p(-extent)/3)
        bottom = top-delta
        geometry_volumes.append((solid_angle/3)*delta*(top**2+top*bottom+bottom**2))
        thickness.append(delta)
        top = bottom
    return {"area_m2": solid_angle*r*r, "thickness_m": np.stack(thickness, axis=1),
            "volume_m3": np.stack(geometry_volumes, axis=1), "min_orientation": float(determinant.min())}


def _energy_check(obs, thermal_change, abs_tol_J, rel_tol):
    values = np.array([getattr(obs, field.name) for field in fields(Energy)], dtype=float)
    if not np.isfinite(values).all() or min(values[3], values[5], values[6]) < 0:
        raise ValueError("Invalid native work/heat/dissipation observation")
    residuals = [math.fsum((values[0], values[1], -values[2], -values[3])),
                 math.fsum((values[3], -values[5], -values[6])),
                 math.fsum((values[4], values[5], -thermal_change))]
    scales = [sum(abs(q) for q in values[:4]), values[3] + values[5] + values[6],
              abs(values[4]) + values[5] + abs(thermal_change)]
    if any(abs(q) > abs_tol_J + rel_tol*scale for q, scale in zip(residuals, scales, strict=True)):
        raise ValueError(f"Unclosed mechanical or thermal budget {residuals}")
    return values, residuals


def advance(state, velocity, dt_s, limits, density_after, temperature_after, energy,
            *, speed_upper_m_s, orientation_floor, energy_abs_J, energy_rel, tangent_rel):
    v, tri, _, mass, old_temp, cp = validate(state)
    thresholds = (orientation_floor, energy_abs_J, energy_rel, tangent_rel)
    if not all(math.isfinite(x) and x > 0 for x in thresholds):
        raise ValueError("Explicit positive acceptance tolerances are required")
    speed_upper = array(speed_upper_m_s, (len(v),))
    if not math.isfinite(dt_s) or dt_s <= 0 or dt_s > min(
        limits.dt(), safe_geometry_time(state, speed_upper, orientation_floor)
    ):
        raise ValueError("The proposed step exceeds an applicable bound")
    velocity = array(velocity, v.shape)
    speed = np.linalg.norm(velocity, axis=1)
    if np.any(speed > speed_upper) or np.any(np.abs(np.sum(velocity*v, axis=1)) > tangent_rel*speed):
        raise ValueError("Velocity violates the declared tangent or speed contract")
    radial = np.sum(v*velocity, axis=1)
    tangent = velocity - v*radial[:, None]
    angle = dt_s*np.linalg.norm(tangent, axis=1)/state.reference_radius_m
    moved = np.cos(angle)[:, None]*v + (np.sinc(angle/np.pi)*dt_s/state.reference_radius_m)[:, None]*tangent
    moved /= np.linalg.norm(moved, axis=1)[:, None]
    _, minimum = geometry(moved, tri)
    if np.any(minimum < orientation_floor):
        raise ValueError("Step failed the orientation gate")
    shape = mass.shape
    density, temp = array(density_after, shape), array(temperature_after, shape)
    heat_change = math.fsum((mass*cp*(temp-old_temp)).ravel())
    ledger, residual = _energy_check(energy, heat_change, energy_abs_J, energy_rel)
    updates = state.snapshot() | {
        "clock_s": state.clock_s + dt_s, "vertices": moved, "density_kg_m3": density,
        "temperature_K": temp, "cumulative_energy_J": np.asarray(state.cumulative_energy_J)+ledger,
    }
    advanced = PatchState.from_snapshot(updates)
    if advanced.clock_s <= state.clock_s:
        raise ValueError("Step does not advance the representable clock")
    measured = measure(advanced)
    if not np.allclose(measured["volume_m3"]*density, mass, rtol=16*np.finfo(float).eps, atol=0):
        raise ValueError("Layer geometry and mass do not close")
    return advanced, {"mass_error_kg": float(np.max(abs(measured["volume_m3"]*density-mass))),
                      "boundary_material_transfer_kg": 0.0, "energy_residual_J": residual,
                      "thermal_change_J": heat_change, **measured}
