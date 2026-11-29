"""Static, non-admitted material and surface ledger on verified ARCANA support."""
import json
import math
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r9"))
from layers import G, digest
from authorities import PIN as AUTHORITIES, NAMES
from tracers import Coordinator, Executor, prepare, state_digest
from r7_science import heat_w, olivine

PIN = json.loads((HERE / "dossier_pin.json").read_text())
PARENTS = {"K40": (39.963998166, {"Ca40": (39.96259086, PIN["K40_to_Ca40_fraction"]),
                                "Ar40": (39.96238312, 1-PIN["K40_to_Ca40_fraction"])}),
           "Th232": (232.0380558, {"Pb208": (207.9766525, 1.)}),
           "U235": (235.0439299, {"Pb207": (206.9758969, 1.)}),
           "U238": (238.0507870, {"Pb206": (205.9744657, 1.)})}


def load(path):
    return json.loads(path.read_text())


def sealed(root, name, pin):
    if digest(root/"MANIFEST.json") != pin:
        raise ValueError("MANIFEST_IDENTITY")
    path = root/name
    if digest(path) != load(root/"MANIFEST.json")["files"][name]:
        raise ValueError("SEALED_MEMBER_IDENTITY")
    return path


def decay(ledger, mass):
    """Use an atom count for branching and an independent heat-effective source model."""
    result = {}
    for name, item in ledger.items():
        parent_mass, branches = PARENTS[name]
        vanished = item["decay_parent_kg_scaled"]*mass
        atoms = vanished/(parent_mass*1.66053906660e-27)
        daughter = {label: dict(atoms=atoms*f, mass_kg=vanished*f*atomic_mass/parent_mass)
                    for label,(atomic_mass,f) in branches.items()}
        if not math.isclose(math.fsum(d["atoms"] for d in daughter.values()), atoms, rel_tol=1e-14):
            raise ValueError("DECAY_ATOM_COUNT")
        heat_rate = heat_w(name, item["reconstructed_parent"]*mass, 0.)
        lamb = math.log(item["factor"])/(210e6*365.25*86400)
        alpha_count = {"Th232":6,"U235":7,"U238":8}.get(name,0)
        result[name] = dict(initial_parent_mass_kg=item["reconstructed_parent"]*mass, comparison_parent_mass_kg=item["today"]*mass,
                            product_atoms_and_mass=daughter, produced_He4_nuclei=atoms*alpha_count,
                            produced_He4_mass_kg_if_neutral=atoms*alpha_count*4.00260325413*1.66053906660e-27,
                            heat_W_at_candidate_210Ma=heat_rate, heat_J_across_210Ma=heat_rate*(-math.expm1(-math.log(item["factor"])))/lamb,
                            production_owner="parent reservoir before transport",transported_daughter_kg=None,
                            initial_daughter_stock_kg=None)
    return result


def shell_geometry(surface, mesh, fields, geography, pre, radius):
    with np.load(surface) as surf, np.load(mesh) as g43, np.load(fields) as orig, np.load(geography) as geo:
        nodes, tris = g43["node_id"], g43["triangle_node_id"]
        idx = np.searchsorted(nodes,tris)
        if not np.array_equal(nodes[idx],tris):
            raise ValueError("MESH_NODE")
        va,vb,vc = np.moveaxis(g43["unit_xyz"][idx],1,0)
        omega = 2*np.arctan2(abs(np.einsum("ij,ij->i", va,np.cross(vb,vc))),
                             1+np.sum(va*vb+vb*vc+vc*va,axis=1))
        ij = [re.fullmatch(r"R6G1D-R(\d{3})-C(\d{3})", key).groups() for key in g43["triangle_parent_cell"]]
        i,j = np.array(ij,dtype=int).T
        height = surf["total_surface_elevation_m"][i,j]
        depth = np.maximum(0, PIN["sea_surface_datum_m"]-height)
        crust_type = orig["physical_crust_domain_id"][i,j]
        crust_thickness = orig["crustal_thickness_m"][i,j]
        admitted = g43["triangle_D12_admitted"].astype(bool)
        ocean = geo["land_ocean_mask"][i,j] == 0
        missing_ocean = ocean & (surf["unknown_total_ocean_elevation_mask"][i,j] | ~np.isfinite(height))
        wet = ocean & ~missing_ocean
        bottom = radius + height
        water_volume = float(np.sum(omega[wet]*depth[wet]*(radius**2-radius*depth[wet]+depth[wet]**2/3)))
        volume = omega*crust_thickness*(bottom**2-bottom*crust_thickness+crust_thickness**2/3)
        accounted = admitted & np.isfinite(volume) & (crust_thickness>0) & ((crust_type==1)|(crust_type>=3))
        if not math.isclose(float(np.sum(omega)),4*math.pi,rel_tol=1e-10):
            raise ValueError("SOLID_ANGLE_CLOSURE")
        rock = {}
        for name, mask in (("oceanic_crust",crust_type==1),("continental_crust",crust_type>=3)):
            m = accounted & mask
            vals = pre["density"][name]
            rock[name] = dict(area_m2=float(np.sum(omega[m])*radius**2),
                mass_kg_bounds=[float(np.sum(volume[m]))*r for r in vals["sensitivity_range"]],
                nominal_kg=float(np.sum(volume[m]))*vals["nominal"])
        seawater = pre["density"]["seawater"]["range"]
        cont = accounted & (crust_type>=3)
        h = crust_thickness[cont]
        flux = surf["continental_reference_surface_heat_flow_w_m2"][i,j][cont]
        finite = np.isfinite(flux)
        t = pre["thermal_properties"]["continental_crust"]
        rho = pre["density"]["continental_crust"]["nominal"]
        k, cp = t["k"]["nominal"], t["Cp"]["nominal"]
        q = pre["radiogenic_heat"]["continental_crust"]["nominal"]
        if not np.any(finite):
            raise ValueError("CONDUCTIVE_COLUMN_SUPPORT")
        d, q_top = h[finite], flux[finite]
        # z counts down from the local rock surface and q is positive upward.
        dT = (q_top*d - 0.5*q*d*d)/k
        heat = rho*cp*(0.5*q_top*d*d - q*d**3/6)/k
        bounds = lambda x: [float(np.min(x)), float(np.max(x))]
        conduction = dict(support_triangles=int(np.sum(finite)), delta_T_K=bounds(dT),
            sensible_enthalpy_above_surface_J_m2=bounds(heat), inferred_basal_flux_W_m2=bounds(q_top-q*d),
            resistance_m2_K_W=bounds(d/k),diffusive_timescale_years=bounds(d*d*rho*cp/k/(365.25*86400)),
            closure="steady PRE conductive column only; exact candidate absolute temperature, CMB, heat-source ownership and latent heat remain unbound",
            isotopes_and_PRE_heating_added_together=False)
        return dict(rock=rock,PRE_conductive_continental_columns=conduction,unknown_or_transitional_rock_area_m2=float(np.sum(omega[~accounted])*radius**2),
                    known_ocean_volume_m3=water_volume,known_ocean_mass_kg_bounds=[water_volume*r for r in seawater],
                    deepest_known_ocean_m=float(np.max(depth[wet])),
                    unresolved_ocean_area_m2=float(np.sum(omega[missing_ocean])*radius**2),
                    D12_unsupported_area_m2=float(np.sum(omega[~admitted])*radius**2),
                    transitional_area_m2=float(np.sum(omega[crust_type==2])*radius**2),
                    all_path_crust_closed=False)


def candidate(id_, row, source, mass, radius, gravity, geometry, pre):
    ferric, kind = id_[1:]
    model = row[kind]
    stocks = model["reservoirs"]
    bulk = source["bulk_kg_per_kg"]
    if not model["passed"] or max(abs(math.fsum(d[e] for d in stocks.values())/v-1) for e,v in bulk.items())>1e-10:
        raise ValueError("SOURCE_ELEMENT_BALANCE")
    ext = {owner:{e:q*mass for e,q in x.items()} for owner,x in stocks.items()}
    if any("Ar" in x for x in stocks.values()):
        raise ValueError("ARGON_DOUBLE_COUNT")
    reserve = model["reserved_argon_kg_kg"]*mass
    if not math.isclose(math.fsum(bulk.values()) + reserve/mass, 1., rel_tol=1e-10):
        raise ValueError("RESERVED_ARGON_SOURCE_LEDGER")
    ext["atmosphere"]["Ar"] = reserve
    quantities = {owner:math.fsum(x.values()) for owner,x in ext.items()}
    area = 4*math.pi*radius**2
    surface = quantities["atmosphere"]*gravity/area
    ocean_rho = pre["density"]["seawater"]["range"]
    crust_min = sum(x["mass_kg_bounds"][0] for x in geometry["rock"].values())
    if not math.isclose(math.fsum(quantities.values()),mass,rel_tol=1e-10):
        raise ValueError("GLOBAL_MASS")
    crust_balance = [quantities["crust"] - sum(k["mass_kg_bounds"][idx] for k in geometry["rock"].values())
                     for idx in (1,0)]
    water_balance = [quantities["hydrosphere"] - v for v in reversed(geometry["known_ocean_mass_kg_bounds"])]
    isotopes = {owner:decay(isos,mass) for owner,isos in model["conditional_isotopes_210_ma"].items()}
    return dict(identifier=id_,schema="ARCANA_CANDIDATE_MATERIAL_V1",element_stock_kg=ext,reservoir_mass_kg=quantities,
                mass_fraction_kg_kg={own:{e:q/quantities[own] for e,q in v.items()} for own,v in ext.items()},
                correlation="one joint LP witness: fixed source O; shared U, ferric choice and volatile case retained together",
                radiogenic=isotopes,material_composition_admitted=False,AGE_Ma_canonical=None,
                redox=dict(ferric_fraction=float(ferric),partial_species=model["partially_bound_species"],
                           argon_reserved_in_stock_kg=reserve,
                           unbound=model["unassigned"],fugacity=None),
                surface=dict(global_thin_air_column_pressure_Pa=surface,free_ocean_surface_absolute_pressure_Pa=surface,
                             deepest_supported_rock_ocean_interface_Pa=[surface+r*gravity*geometry["deepest_known_ocean_m"] for r in ocean_rho],
                             actual_surface_pressure_map=None, atmospheric_temperature_K=None, water_balance_for_unresolved_kg=water_balance,
                             water_minimum_compatible=water_balance[1]>=0),
                crust_mass_balance_for_unresolved_kg=crust_balance,crust_minimum_compatible=quantities["crust"]>=crust_min,
                mantle_phase=dict(candidate="SLB2011 solid and separate liquid authorities; RTpress scoped",phase=None,
                                  domain="G43 shallow diagnostic and PRE nominal/range; no matched multi-oxide liquid for whole path"),
                core_phase=dict(candidate="separate K14, pure iron and Wei Fe-Ni data", phase=None,
                                light_elements_eos=None),
                interface_exchange=dict(actual_mass_flux_kg_s=None,actual_energy_flux_W=None,
                  admissible_bound="Require diffusion coefficient D, area A and jump dc over thickness L; require k, L, temperature jump for conduction",
                  transport_and_reaction_owner="explicit donor/receiver; trace stock in kg; partition segregated from reaction; Deep separate"),
                thermal=dict(PRE_potential_temperature=pre["reference_temperatures"]["potential_temperature_K"],
                             PRE_sensible_enthalpy_reference="integral of Cp dT relative to declared local anchor",
                             PRE_continental_Cp=pre["thermal_properties"]["continental_crust"]["Cp"],
                             PRE_continental_k=pre["thermal_properties"]["continental_crust"]["k"],
                             PRE_volumetric_heating_comparator=pre["radiogenic_heat"],
                             do_not_add_PRE_radiogenic_comparator_to_isotope_heat=True,
                             thermal_resistance_m2_K_W=None,latent_enthalpy_J_per_kg=None))


def mantle_gate(r8):
    scope = load(HERE/"mantle_pin.json")
    coverage = load(sealed(r8,"coverage.json",PIN["R8_manifest"]))
    mask = sealed(r8,"RTpress_domain.npz",PIN["R8_manifest"])
    pressure = scope["anchor_pressure_GPa"]*1e9
    with np.load(mask) as z:
        p, t, valid = z["p_pa"], z["t_k"], z["interpolation_cells"]
        rows = []
        for temp in scope["candidate_temperature_sensitivity_K"]:
            i,j = np.searchsorted(p,pressure)-1, np.searchsorted(t,temp)-1
            status = ("OUTSIDE_GRID" if not (0<=i<valid.shape[0] and 0<=j<valid.shape[1]) else
                      "INTERPOLABLE_PURE_LIQUID_ONLY" if valid[i,j] else "INTERNAL_UNQUALIFIED_CELL")
            controls = {a["source"]: ("BELOW_ANALOGUE_SOLIDUS" if temp<a["solidus_K"][0] else
                                     "ABOVE_ANALOGUE_SOLIDUS" if temp>a["solidus_K"][1] else "OVERLAP")
                        for a in coverage["melt_controls"]}
            rows.append(dict(T_K=temp,P_Pa=pressure,RTpress_status=status,comparison_only=controls,
                             granted_local_phase=None))
    return dict(rows=rows,mask_sha256=digest(mask),scope=scope,transition_admitted=False)


def rheology():
    # Local comparison only. A laboratory secant does not close a tensorial
    # nonlinear homogenization or stand in for an unmeasured mineral.
    phase = olivine(50e6,2e9,1573,.001,0,"olivine_HK03_comparison")
    eta = phase["scalar_secant_Pa_s"]
    return dict(olivine_endmember_secant_Pa_s=eta,comparison_conditions={"P_Pa":2e9,"T_K":1573,"stress_Pa":50e6,"grain_m":.001,"dry":True},
                missing_assemblage_phases=["pyroxene","garnet","bridgmanite","ferropericlase","liquid"],
                two_phase_experiment={"citation":"https://www.sciencedirect.com/science/article/pii/S0012821X02007458",
                 "strain_rate_ratio":5,"same_stress":True,"comparison_melt_volume_fractions":[.02,.08],
                 "scope":"hydrous olivine–basalt experiment; different state than dry endmember, no combination"},
                domain="Voigt/Reuss requires paired local phase secants and fractions; nonlinear tensorial closure unqualified",
                universal_viscosity=None)


def execute(out, source, r8, r9, g43):
    if (subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()!=PIN["source_head"]
            or subprocess.check_output(["git","-C",str(source),"status","--porcelain"])):
        raise ValueError("SOURCE_LOCK")
    for n in NAMES:
        if digest(source/n)!=AUTHORITIES["source_sha256"][n]:
            raise ValueError("SOURCE_SHA")
    closure = source/"R6_T0_B_PANGAEA_LIKE_V2_OCEAN_SURFACE_CLOSURE.json"
    if digest(closure)!=PIN["surface_closure_sha256"]:
        raise ValueError("SURFACE_CLOSURE_SHA")
    surface = load(closure)["materialized"]
    fields = source/surface["field_package_path"]
    if digest(fields)!=surface["field_package_sha256"]:
        raise ValueError("SURFACE_FIELDS_SHA")
    pre = load(source/NAMES[1])
    mesh = sealed(g43,"T0_THERMAL_SOURCE_PACKET.npz",AUTHORITIES["G43_manifest"])
    world_manifest = load(source/NAMES[0])
    geographic = source/world_manifest["payload"]["relative_path"]
    if digest(geographic)!=world_manifest["payload"]["sha256"]:
        raise ValueError("GEOGRAPHIC_PAYLOAD")
    world = world_manifest["planetary_constants"]
    radius, g = world["mean_radius_m"], world["surface_gravity_m_s2"]
    omega = 2*math.pi/world["sidereal_rotation_period_s"]
    gravity = dict(r_m=radius,g_m_s2=g,mass_candidate_kg=g*radius**2/G,
                   effective_alt_newtonian_g_m_s2=g+omega**2*radius,
                   effective_alt_mass_candidate_kg=(g+omega**2*radius)*radius**2/G,
                   recommendation=PIN["radii_conventions"][0],authority="PENDING_SPECIFIC_AUTHOR_RATIFICATION")
    geometry = shell_geometry(fields,mesh,source/NAMES[2],geographic,pre,radius)
    bulk = load(sealed(r8,"stocks_final.json",PIN["R8_manifest"]))
    spec = load(sealed(r9,"speciation.json",PIN["R9_manifest"]))
    index = {(r["scenario"],r["ferric"]):r for r in spec["alternatives"]}
    if len(index)!=8:
        raise ValueError("WITNESS_COUNT")
    scenarios = [candidate(k,index[tuple(k[:2])],bulk["scenarios"][k[0]],gravity["mass_candidate_kg"],radius,g,geometry,pre)
                 for k in PIN["scenarios"]]
    dossier = dict(scope="conditional correlated witness subset, no planetary solve",gravity=gravity,geography=geometry,scenarios=scenarios,assemblage_rheology=rheology(),mantle_domain_screen=mantle_gate(r8),
                   provenance={"SOURCE":PIN["source_head"],"world_PRE":AUTHORITIES["source_sha256"],"closure":digest(closure),
                               "surface_fields":digest(fields),"geographic_payload":digest(geographic),"G43":digest(mesh),"R8":PIN["R8_manifest"],"R9":PIN["R9_manifest"],
                               "decay":PIN["decay_citation"],"heat":PIN["heat_citation"]},
                   material_contract={"extensive":["mass","element_stock","isotope","tracer","enthalpy"],
                      "intensive":["concentration","mineral_fraction","viscosity","temperature","pressure"],
                      "geometric_support":["owner","mask","bbox","lineage","resolution","uncertainty"],
                      "conservation":["unique owner","paired debit and credit","phase-partition balance","reaction stoichiometry"],
                      "future_replay_requires":"native anchor and solver; interpolation is derived, not newly resolved physical evolution",
                      "canonical_Deep":"separate authority"},canonical_epoch=None,physical_admission=False)
    out.mkdir()
    path = out/"dossier.json"
    path.write_text(json.dumps(dossier,indent=2,allow_nan=False)+"\n")
    st = Coordinator(out/"history")
    try:
        state = state_digest(dossier)
        with Executor(prepare,2,2,seconds=60) as executor:
            st.ingest(executor,[(state,out,dict(parents=[],files={path.name:{"sha":digest(path)}},
                domain="R10_STATIC_MATERIAL_DOSSIER",semantics="stored_exact",canonical_epoch=None,time=None,bbox=None,
                anchor=None,mask="PRE_G43_D12_UNKNOWN_PRESERVED",uncertainty="joint conditional scenarios"))],"zlib6")
        st.restore(state,out/"restored")
        if digest(out/"restored"/path.name)!=digest(path):
            raise ValueError("MATERIAL_RESTORE")
        (out/"receipt.json").write_text(json.dumps(dict(state_id=state,dossier_sha256=digest(path),restore_exact=True),indent=2)+"\n")
    finally:
        st.db.close()

if __name__ == "__main__":
    execute(*(Path(x) for x in sys.argv[1:]))
