"""Independent audit of recovered surface evidence and two source-bound PRE columns."""
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys
import zlib

import numpy as np
from numpy.polynomial import Polynomial

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r12"))
from gravity import digest, load, sealed
from ensemble import R10, Task
from physics import map_inventory
from dossier import PARENTS
from speciation import PIN as ISOTOPES
from thermal import NUCLIDES

PIN = load(HERE / "contract.json")
AMU = 1.66053906660e-27
ALPHA = {"K40": 0, "Th232": 6, "U235": 7, "U238": 8}
TOL = PIN["thermal"]["closure_tol"]


def check(a, b, tol=TOL):
    return math.isclose(a, b, rel_tol=tol, abs_tol=0.)


def restore(surface, dest):
    receipt = load(surface / "receipt.json")
    if set(receipt["files"]) != {"surface.json", "surface_loads.npz"} or not receipt["byte_exact"]:
        raise ValueError("SURFACE_RECEIPT")
    with sqlite3.connect((surface / "history/catalog").resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        state = db.execute("SELECT manifest FROM states WHERE id=?", (receipt["state_id"],)).fetchone()
    record = json.loads(state[0])
    canonical = json.dumps(load(surface / "surface.json"), sort_keys=True, separators=(",", ":"), allow_nan=False)
    if hashlib.sha256(canonical.encode()).hexdigest() != receipt["state_id"]:
        raise ValueError("SURFACE_STATE_DIGEST")
    if (record["domain"], record["parents"], record["semantics"], record["time"], record["canonical_epoch"]) != (
        "R13_STATIC_CANDIDATE_SURFACE", [], "stored_exact", None, None
    ) or record["source_lineage"] != load(surface / "surface.json")["prior_sha256"]:
        raise ValueError("SURFACE_LINEAGE")
    dest.mkdir()
    refs = []
    for name, info in record["files"].items():
        raw = []
        for sha, codec, n in info["chunks"]:
            if codec != "zlib6" or len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha):
                raise ValueError("CHUNK_ID")
            data = zlib.decompress((surface / "history/chunks" / f"{sha}.{codec}").read_bytes())
            if len(data) != n or hashlib.sha256(data).hexdigest() != sha:
                raise ValueError("CHUNK_INTEGRITY")
            raw.append(data)
            refs.append(sha)
        path = dest / name
        with path.open("xb") as f:
            f.write(b"".join(raw))
        wanted = receipt["files"][name]["sha"]
        if wanted != info["sha"] or any(digest(p) != wanted for p in (path, surface/name, surface/"restored"/name)):
            raise ValueError("SURFACE_BYTE_MISMATCH")
    if len(refs) != receipt["chunks"] or set(record["files"]) != set(receipt["files"]):
        raise ValueError("SURFACE_MEMBER_COUNT")
    return dict(**receipt, unique_chunks=len(set(refs)), independent_decode=True)


def nuclear(source, saved, mass):
    yearly = 365.25 * 86400.
    totals = {}
    by_owner = {}
    for owner, entries in source["radiogenic_isotopes_by_owner"].items():
        ledger = saved["radiogenics"][owner]
        stocks = source["allocation_kg_per_kg"][owner]
        isotope = source["isotope_kg_kg"][owner]
        initial, final, products, energy = {}, {}, {}, {}
        for name, entry in entries.items():
            atomic, branches = PARENTS[name]
            parent = name.rstrip("0123456789")
            if ledger[name]["initial_daughter_stock_kg"] is not None or ledger[name]["actual_daughter_inventory"] is not None:
                raise ValueError("DAUGHTER_INITIAL_STOCK")
            if entry["production_owner"] != "parent reservoir before transport" or ledger[name]["actual_transport_kg"] is not None:
                raise ValueError("DAUGHTER_OWNER")
            initial_mass = entry["initial_parent_mass_kg"]
            comparison = isotope[name] * mass
            lam = math.log(2) / (ISOTOPES["isotope_half_life_years"][name] * yearly)
            duration = ISOTOPES["t0_age_years"] * yearly
            lost_mass = comparison * math.expm1(lam * duration)
            decays = lost_mass / (atomic * AMU)
            watts = initial_mass * NUCLIDES[name][1]
            heat = watts * -math.expm1(-lam * duration) / lam
            values = [(initial_mass, comparison + lost_mass), (entry["comparison_parent_mass_kg"], comparison),
                      (ledger[name]["decays"], decays), (ledger[name]["heat_W"], watts),
                      (ledger[name]["thermalized_energy_J_over_interval"], heat),
                      (ledger[name]["conditional_alpha_count"], ALPHA[name]*decays)]
            alpha_mass = ALPHA[name] * decays * 4.00260325413 * AMU
            values.append((entry["produced_He4_mass_kg_if_neutral"], alpha_mass))
            produced = ledger[name]["conditional_daughter_production"]
            if set(produced) != set(branches):
                raise ValueError("RADIOGENIC_BRANCH_IDS")
            products["He"] = products.get("He", 0.) + alpha_mass
            baryons = 4 * ALPHA[name] * decays
            for daughter, (atomic_daughter, branch) in branches.items():
                count = decays * branch
                element = daughter.rstrip("0123456789")
                baryons += int(daughter[len(element):]) * count
                values.extend(((produced[daughter]["atoms"], count), (produced[daughter]["mass_kg"], count*atomic_daughter*AMU)))
                products[element] = products.get(element, 0.) + produced[daughter]["mass_kg"]
            values.append((baryons, int(name[len(parent):]) * decays))
            if not all(check(a, b) for a, b in values):
                raise ValueError(f"RADIOGENIC_LEDGER:{owner}/{name}")
            initial[parent] = initial.get(parent, 0.) + initial_mass
            final[parent] = final.get(parent, 0.) + comparison
            energy[name] = dict(power_W=watts, thermalized_J=heat, initial_kg=initial_mass,
                                comparison_kg=comparison, conditional_decays=decays)
        excess = {e: v - stocks[e]*mass for e,v in initial.items() if v > stocks[e]*mass*(1+TOL)}
        if any(v > stocks[e]*mass*(1+TOL) for e,v in final.items()):
            raise ValueError(f"COMPARISON_ISOTOPE_OVERDRAFT:{owner}")
        mass_defect = math.fsum(initial.values()) - math.fsum(final.values()) - math.fsum(products.values())
        by_owner[owner] = dict(parent_initial_kg=initial, parent_comparison_kg=final, daughter_production_kg=products,
                               initial_daughters_kg=None, transport=None, nuclides=energy,
                               neutral_atomic_mass_defect_kg=mass_defect, initial_parent_excess_over_frozen_element_kg=excess,
                               reaction_element_delta_kg={e: final.get(e,0.)-initial.get(e,0.)+products.get(e,0.)
                                                          for e in initial.keys()|products.keys()})
        for element, amount in stocks.items():
            totals[element] = totals.get(element, 0.) + amount
    if not check(sum(totals.values()), 1.):
        raise ValueError("ELEMENT_MASS_CLOSURE")
    return dict(owners=by_owner, element_kg_per_kg=totals, thermalized_energy_includes_only_heat_effective_part=True,
                source_location="parent owner; daughter retention unknown", initial_daughter_stock=None,
                joint_T0_element_and_parent_budget_pass=not any(v["initial_parent_excess_over_frozen_element_kg"]
                                                                  for v in by_owner.values()))


def layer(p, idx, name, boundary, reference):
    prefix = f"layer{idx}_"
    start, end = (p[prefix + k] for k in ("z0_m", "z1_m"))
    k, rho, cp, heat = (p[f"{name}_{prop}"] for prop in
                       ("conductivity_w_m_k", "density_kg_m3", "cp_j_kg_k", "heat_production_w_m3"))
    T = Polynomial([p[prefix + k] for k in ("c0_k", "c1_k_m", "c2_k_m2", "c3_k_m3")])
    h = end - start
    gradient = T.deriv()
    depths = [0., h, *(z.real for z in gradient.deriv().roots() if np.isreal(z) and 0 < z.real < h)]
    q0, q1 = k * gradient(0.), k * gradient(h)
    if h <= 0 or min(k, rho, cp, min(gradient(depths))) <= 0 or heat < 0:
        raise ValueError("COLUMN_LAYER_DOMAIN")
    if not all(check(a,b) for a,b in zip((T(0.), T(h), q0, q1), boundary, strict=True)):
        raise ValueError("PRE_BOUNDARY_PARITY")
    sensible = rho * cp * ((T-reference).integ()(h) - (T-reference).integ()(0.))
    eulerian_storage = q1-q0+heat*h
    gx, gw = np.polynomial.legendre.leggauss(6)
    sampled = .5*h*(gw @ (k*T.deriv(2)(.5*h*(gx+1))+heat))
    if not check(sampled, eulerian_storage):
        raise ValueError("COLUMN_POLYNOMIAL_ENERGY")
    return dict(layer=name, depth_m=[start,end], boundary_T_K=[T(0.),T(h)], upward_flux_W_m2=[q0,q1],
                rho_kg_m3=rho, heat_W_m3=heat, heat_W_m2=heat*h, conductivity_W_m_K=k, cp_J_kg_K=cp,
                sensible_enthalpy_relative_to_top_J_m2=sensible,
                sensible_specific_enthalpy_endpoints_J_kg=[cp*(T(0.)-reference),cp*(T(h)-reference)],
                steady_residual_W_m2=eulerian_storage, polynomial_storage_integral_W_m2=float(sampled),
                implied_storage_K_s_at_endpoints=((k*T.deriv(2)(np.array([0.,h]))+heat)/(rho*cp)).tolist(),
                declared_storage_W_m2=rho*cp*p["transient_rate_k_s"]*h if p["transient_rate_present"] else None), T


def surface_loads(r11, folder, candidate, gravity):
    mesh = sealed(r11, "geography/triangle_ledger.npz", PIN["R11_manifest"])
    radius, mu = gravity["R_reference_m"], gravity["GM_m3_s2"]
    x, w = np.polynomial.legendre.leggauss(64)
    with np.load(mesh) as z, np.load(folder/"surface_loads.npz") as loads:
        wet = z["ocean_elevation_known"].astype(bool)
        if any(not np.array_equal(loads[k], z[k]) for k in ("parent_cell", "crust_owner", "PRE_D12")) or not np.array_equal(loads["wet"],wet):
            raise ValueError("SURFACE_GEOMETRY_ALIGNMENT")
        omega = z["solid_angle_sr"]
        elevation = z["rock_top_elevation_m"]
        rock = radius + elevation
        base = np.where(wet, radius, rock)
        top = radius + PIN["surface"]["top_altitude_m"]
        span = (top-base)/2.
        volume = math.fsum(omega[wet]*(-elevation[wet])*(radius**2+radius*rock[wet]+rock[wet]**2)/3.)
        if not check(volume,candidate["geometry"]["ocean_volume_m3"]):
            raise ValueError("SURFACE_WET_VOLUME")
        residuals = []
        salinities = []
        for case in candidate["candidate_cases"]:
            density = case["total_ocean_kg"]/volume
            salinities.append(case["solutes_kg"]/case["total_ocean_kg"])
            if not check(density, case["ocean_density_kg_m3"]) or not check(case["water_liquid_kg"]+case["solutes_kg"],case["total_ocean_kg"]):
                raise ValueError("OCEAN_BOOKKEEPING")
            for curve in case["atmosphere_curves"]:
                T = curve["temperature_K"]
                k = 8.31446261815324 * T / case["molar_mass_dry_air"]
                p0 = curve["reference_sea_air_pressure_Pa"]
                integral = 0.
                for nodal, weight in zip(x,w,strict=True):
                    r = base + (nodal+1)*span
                    integral += weight * (omega @ (p0*np.exp(-mu*(r-radius)/(k*radius*r))*r*r*span/k))
                rel = abs(integral/case["inventories_kg"]["atmosphere"]-1.)
                air = p0*np.exp(-mu*(base-radius)/(k*radius*base))
                fluid = np.where(wet, density*mu*(-elevation)/(rock*radius),0.)
                label = case["case"]
                absolute_error = max(float(np.max(abs(air-loads[f"{label}_interface_{T}"]))),
                                     float(np.max(abs(air+fluid-loads[f"{label}_rock_{T}"]))))
                # Compare the cancellation-prone difference of reciprocal radii
                # with the equivalent depth formula at floating-point resolution.
                rounding_budget = 8*np.finfo(float).eps * mu/radius * (density + p0/k)
                if rel > TOL or absolute_error > rounding_budget:
                    raise ValueError(f"SURFACE_LOAD_PARITY:{rel}:{absolute_error}:{rounding_budget}")
                load_error = absolute_error/p0
                residuals.append((rel,load_error))
    return dict(relative_air_mass_error_64_point=max(x[0] for x in residuals),
                max_pointwise_load_error_scaled_by_sea_air_pressure=max(x[1] for x in residuals),
                ocean_volume_m3=volume, solute_mass_fraction_candidate_range=[min(salinities),max(salinities)],
                physical_salinity=None, physical_sea_level=None, atmosphere_state=None,
                limitations=["Dry ideal N2/O2/Ar mixture, isothermal with a finite 100 km cutoff and Newtonian radial gravity",
                             "Global constant-density ocean envelope on the fixed authorial zero datum",
                             "Temperature, stratification, circulation, sea-level adjustment and climate forcings remain unbound"])


def columns(g43, r11, surface, gravity, source):
    pin = load(HERE.parent/"r6_t0_r9/pin.json")["G43_manifest"]
    g43_packet = sealed(g43, "T0_THERMAL_SOURCE_PACKET.npz", pin)
    triangles = sealed(r11, "geography/triangle_ledger.npz", PIN["R11_manifest"])
    out = []
    with np.load(g43_packet) as z, np.load(triangles) as geo, np.load(surface/"surface_loads.npz") as loads:
        for n in PIN["thermal"]["nodes"]:
            idx, = np.flatnonzero(z["node_id"] == n)
            incident = np.any(z["triangle_node_id"] == n, axis=1)
            cells = z["triangle_parent_cell"]
            owner = z["owner_cell"][idx]
            local = incident & (cells == owner)
            unknown = str(z["conditional_node_support"][idx])
            p = dict(zip(z["pre_fields"], z["pre_records"][idx], strict=True))
            if not local.any() or not np.all(z["triangle_D12_admitted"][incident]) or not check(np.linalg.norm(z["unit_xyz"][idx]),1.):
                raise ValueError("COLUMN_GEOMETRY_SUPPORT")
            if not np.array_equal(geo["parent_cell"][local], cells[local]) or not np.array_equal(loads["parent_cell"], geo["parent_cell"]):
                raise ValueError("COLUMN_TRIANGLE_ALIGNMENT")
            if not np.all(geo["PRE_D12"][local]) or not np.all(loads["wet"][local] == (p["owner_domain_id"] == 1)):
                raise ValueError("COLUMN_SURFACE_OWNERSHIP")
            levels = [p[k] for k in ("surface_temperature_k","moho_temperature_k","lab_temperature_k")]
            flux = [p[k] for k in ("surface_heat_flow_w_m2","moho_flux_w_m2","lab_flux_w_m2")]
            parts, polys = zip(*(layer(p, j+1, name, (levels[j],levels[j+1],flux[j],flux[j+1]), levels[0])
                                 for j,name in enumerate(("crust","mantle"))), strict=True)
            c, m = parts
            moho, lab = p["crust_thickness_m"], p["lab_depth_m"]
            if (c["depth_m"], m["depth_m"]) != ([0., moho], [moho, lab]) or not check(lab-moho, p["mantle_lithosphere_thickness_m"]):
                raise ValueError("COLUMN_LAYER_GEOMETRY")
            depth = z["depth_m"]
            lit = depth <= lab
            evals = np.where(depth[lit] < moho, polys[0](depth[lit]), polys[1](depth[lit]-moho))
            if np.max(abs(evals-z["numeric_column_temperature_K"][lit,idx])) > 2e-7:
                raise ValueError("COLUMN_G43_REPLAY")
            pressures = np.concatenate([loads[k][local] for k in loads.files if "_rock_" in k])
            points = np.unique(np.r_[depth[lit],moho,lab])
            lith = gravity["g_Newtonian_m_s2"] * (c["rho_kg_m3"]*np.minimum(points,moho)+m["rho_kg_m3"]*np.maximum(0.,points-moho))
            declared = p["transient_rate_present"] == 1
            energy_matches = bool(declared) and all(check(v["declared_storage_W_m2"],v["steady_residual_W_m2"]) for v in parts)
            isotope_alternative = {case["case"]: {owner: sum(v["heat_W"] for v in case["radiogenics"][owner].values())
                                                  for owner in ("oceanic_crust" if p["owner_domain_id"]==1 else "continental_crust", "mantle")}
                                   for case in source["candidate_cases"]}
            out.append(dict(node=n, PRE_owner=owner, unit_xyz=z["unit_xyz"][idx].tolist(), support=unknown,
                            incident_triangle_ids_1_based=(np.flatnonzero(incident)+1).tolist(),
                            owner_triangle_ids_1_based=(np.flatnonzero(local)+1).tolist(),
                            layers=parts, declared_PRE_storage_balance_pass=energy_matches,
                            steady_energy_closure_pass=all(abs(v["steady_residual_W_m2"])<=TOL for v in parts),
                            budget_qualification="PRE declared local storage" if energy_matches else "static profile only; storage required but absent from authority",
                            absolute_pressure=dict(scope="owner triangles; surface load plus plane-parallel constant-g PRE lithostatic proxy",
                                surface_Pa=[float(pressures.min()),float(pressures.max())],
                                profile=[[z,p,float(p+pressures.min()),float(p+pressures.max())] for z,p in zip(points,lith,strict=True)]),
                            below_LAB_thermodynamic_admission=False,
                            isotope_alternative_owner_W=isotope_alternative, isotope_local_W_m3=None, combined_heat_source=False))
    return dict(G43_sha256=digest(g43_packet), columns=out, physical_elapsed_time_s=0, latent_enthalpy=None)


def reduced_audit(path, source):
    rows = load(path)["candidates"]
    result = {}
    for saved, candidate in zip(rows, source["rows"], strict=True):
        name = (candidate["family"],candidate["variant"])
        if (saved.get("worker_task_sha256", saved["case"]) != Task(name, None).id or saved["inventory"] != map_inventory(candidate["result"])
                or len(saved["stencil"]) != PIN["reduced"]["max_frozen_evaluations"]):
            raise ValueError("REDUCED_CANDIDATE_PAIR")
        maximum = {}
        for point in saved["stencil"]:
            for k, value in point.get("frozen_minus_equilibrated", {}).items():
                expected = point["frozen"][k]-point["equilibrated"][k]
                if not check(value, expected):
                    raise ValueError("REDUCED_PROPERTY_DELTA")
                maximum[k] = max(maximum.get(k,0.),abs(value))
        result["/".join(name)] = dict(task_sha256=Task(name, None).id,qualified=saved["qualified"],
                                      maximum_absolute_frozen_minus_equilibrated=maximum,
                                      differential_frozen_minus_equilibrated=saved["differential_frozen_minus_equilibrated"])
    return result


def run(out, surface, r11, r12, r8, g43, reduced):
    out.mkdir()
    info = restore(surface, out/"surface_restored")
    candidate = load(surface/"surface.json")
    cert = load(sealed(r12,"gravity_certificate.json",PIN["R12_manifest"]))
    dossier = load(sealed(r12,"ensemble_retry/ensemble.json",PIN["R12_manifest"]))
    nuclear_results = {}
    parent_stocks = load(sealed(r8, "stocks_final.json", R10["R8_manifest"]))["scenarios"]
    for row, recorded in zip(dossier["rows"],candidate["candidate_cases"],strict=True):
        case = row["family"]+"_"+row["variant"]
        if recorded["case"] != case:
            raise ValueError("SURFACE_CANDIDATE_ORDER")
        audit = nuclear(row["result"], recorded, cert["derived_mass_total_kg"])
        nuclear_results[case]=audit
        target = parent_stocks[row["result"]["conditioned_against_R11"][0]]["bulk_kg_per_kg"]
        errors = {e: abs(audit["element_kg_per_kg"][e] - v)/v for e,v in target.items()}
        if max(errors.values()) > TOL:
            raise ValueError("R8_FAMILY_ELEMENT_INVENTORY")
        audit["max_relative_error_vs_R8_family_element_stock"] = max(errors.values())
    result = dict(history=info, surface=surface_loads(r11,surface,candidate,cert), radiogenic=nuclear_results, reduced=reduced_audit(reduced,dossier),
                  thermal=columns(g43,r11,surface,cert,candidate))
    with (out/"static_audit.json").open("x") as f:
        json.dump(result, f, indent=2, allow_nan=False, default=lambda v: v.item())
        f.write("\n")


if __name__ == "__main__":
    run(*(Path(x) for x in sys.argv[1:]))
