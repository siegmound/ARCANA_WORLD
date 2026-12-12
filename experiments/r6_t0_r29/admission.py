"""Adjudicate the original gate against scoped R29 observations."""
from itertools import product
from math import exp
from pathlib import Path
import sys

from scipy.optimize import brentq

from baseline import HERE, PARENT, REPO, read, sha, write

sys.path.insert(0, str(HERE.parent / "r6_t0_r28"))
from atmosphere import R12, member, sealed


def deep(work, parent):
    report = read(parent / "deep.json")
    pdf = work / "property-sources/Morrison2018.pdf"
    v0, k0, kp = 22.952, 125.2, 6.38
    dv, dk, dkp = 0.072, 4.6, 0.12
    mass = (0.8*55.845 + 0.1*58.6934 + 0.1*28.085)*1e-3

    def vinet(v, k, derivative):
        def residual(x):
            return 3*k*(1-x)/x**2*exp(1.5*(derivative-1)*(1-x)) - 150
        volume = v*brentq(residual, 0.5, 1.)**3
        return volume, 2*mass/(6.02214076e23*volume*1e-30)

    volume, density = vinet(v0, k0, kp)
    corners = [vinet(v, k, d)[1] for v, k, d in
               product((v0-dv, v0+dv), (k0-dk, k0+dk), (kp-dkp, kp+dkp))]
    report["core"].update(
        verdict="PARTIAL_COLD_HCP_DENSITY_AND_HOT_PHASE_BOUNDARY",
        new_cold_property={
            "P_GPa": 150, "T_K": 300, "phase": "hcp", "composition": "Fe0.8Ni0.1Si0.1",
            "source": "https://doi.org/10.1029/2017JB015343", "pdf_sha256": sha(pdf),
            "source_support_GPa": [21.6, 175], "source_table": 1,
            "V0_A3_per_two_atom_cell": [v0, dv], "K0_GPa": [k0, dk], "Kprime": [kp, dkp],
            "interpolated_volume_A3": volume, "interpolated_density_kg_m3": density,
            "density_parameter_corner_sensitivity_kg_m3": [min(corners), max(corners)],
            "uncertainty": "Marginal parameter rectangle without covariance or confidence coverage."
        },
        consumer="Cold alloy compression comparator and EOS regression",
        missing_join="Hot coexisting solid/liquid densities, composition partition and a common Gibbs and caloric reference.",
        admission="Cold local property and hot phase boundary independently supported. All-path EOS blocked.")
    report["dry"].update(consumer="Mantle buoyancy and phase/melt material closure",
        required="Phase-resolved PVT, modal fractions, spin/redox and caloric derivatives near 40 GPa and 1885 K.",
        additional_thermal_regime_comparator="https://doi.org/10.1029/2011GL049915",
        uncertainty="No validated interpolation across the required composition/spin and thermal join.",
        admission="Existing scoped local solids evidence retained. Hot target and all-path closure blocked.")
    report["hydrous"].update(consumer="Hydrous melting and water/heat transport",
        required="Run-level melt and mineral fractions, water partition, composition/redox and independent caloric reference.",
        uncertainty="Study ranges cannot bound the exact experimental join.",
        admission="Local exact benchmark and all-path closure blocked.")
    write(work / "deep.json", report)


def climate(work, parent):
    base = REPO.parent
    p22 = next((base/"ARCANA_R6_T0_R22_DELIVERY_NEW01/extracted").iterdir())
    p25 = next((base/"ARCANA_R6_T0_R25_DELIVERY_NEW01/github-remote-restore").iterdir())
    r24 = read(HERE.parent/"r6_t0_r24/receipt.json")
    r26 = read(HERE.parent/"r6_t0_r26/contract.json")
    design_file = member(p22,"t0_review.json",r24["verified_parents"]["22"]["manifest_sha256"])
    candidates_file = member(p25,"feasibility_v2.json",r26["R25_GitHub"][0])
    review = read(design_file)
    cryo = read(parent/"cryosphere.json")
    by_id = {row["candidate_id"]:row for row in read(candidates_file)["candidates"]}
    supports = []
    for case in cryo["cases"]:
        row = by_id[case["candidate"]]
        supports.append({
            "candidate":case["candidate"], "scenario":row["scenario"], "dry_species_kg":row["dry_species_kg"],
            "water_vapor_kg":row["vapor_kg"], "liquid_kg":row["liquid_kg"], "solute_kg":row["solutes_kg"],
            "global_conditional_surface_pressure_Pa":row["moist_pressure_Pa"], "ocean_support":row["ocean"]
        })
    write(work/"climate.json",{
        "verdict":"BLOCKED_STELLAR_FORCING_AND_DATED_VERTICAL_GEOGRAPHIC_SUPPORT",
        "scope":"Frozen noncanonical contract for one uninterrupted dated SOURCE-mapped diagnostic.",
        "R22_design_sha256":sha(design_file), "R25_candidates_sha256":sha(candidates_file),
        "R28_cryosphere_sha256":sha(parent/"cryosphere.json"),
        "review_witnesses":{"dossiers":6,"original_witnesses":12,"factorial_descriptors":48,
                            "R25_diagnostics":36,"conditional_stock_joins":18},
        "R22_analogue_geometry":review["baseline"],
        "review_options":[{k:a[k] for k in ("id","stellar_flux_W_m2_at_1_AU","spectrum","atm","ocean","surface")}
                          for a in review["alternatives"]],
        "required_authority":{"SOURCE_date":None,"candidate":None,"stellar_luminosity_W":None,"spectral_dataset":None,
                              "orbit":None,"rotation":None,"phase":None,"integration_interval":None},
        "provider_review":{"ExoPlaSim":"Existing external T21/L10 wet-mask and restart diagnostics. Proposed uninterrupted native climate only after radiation/composition and geographic mapping preflight.",
                           "NEMO":"Qualified Contract A volume/tracer comparator only. Surface water/heat exchange still requires independent physical ends.",
                           "ASPECT":"Terrain influence through owned geometry. Static manufactured mechanics is independent of climate forcing.",
                           "R20_aquaplanet":"Method comparison only."},
        "inputs_and_output_contract":cryo["climate_diagnostic_proposal"],
        "SOURCE_ownership":cryo["data"], "conditional_candidate_support":supports,
        "mapping":{"horizontal":"Intersect provider footprints with dated SOURCE triangles. Conserve area-weighted extensive quantities and preserve disjoint owners, mixed fractions, unmapped land/ocean, and coastal elevation.",
                   "vertical":"Bind native sigma interfaces to pressure, height and terrain datum. Carry cap and unsupported columns separately. Audit mass and humidity remapping against independently integrated stocks.",
                   "uncovered_regions":"Explicit unknowns with area, elevation/support and contributing uncertainty."},
        "acceptance":"Freeze tolerances after source and provider binding. Independently validate mapped area, humidity and pressure, closure of observed shortwave/longwave and surface posts, and a resolved local freezing margin with persistence.",
        "cryosphere":{"verdict":cryo["verdict"],"alternatives":cryo["cases"],
                      "floating":"Require persistent wet-cell temperatures, TEOS-10 freezing, buoyancy/displacement, brine, solute, heat and load posts.",
                      "grounded":"Require dated owned bed and elevation, cold persistence, thickness, gravity/loading, accumulation and runoff destination.",
                      "eligible_area_m2":None,"thickness_m":None,"geographic_ice_kg":None,
                      "unassigned":"The conditional reserve remains attached to each candidate with phase and geography unresolved."},
        "executions":0,"canonical":False
    })


REQUIREMENTS = (
    ("PASS","R12 Newtonian certificate used independently in the cap gravity bound.",
     None,"Hydrostatic and geodetic reference","R12 Newtonian kernel","Independent spherical fixture already observed.",
     "R12 scoped radius/gravity and derived mass identities","None within this scope","Buoyancy, load and height datum"),
    ("PARTIAL","R29 resolves a source hypothesis for independent ocean mass. The native saline and exact topology joins are missing.",
     "Physical solvent/solute stocks, conserved species, redox, isotope and volatile ownership","Ocean and resource ledgers",
     "NEMO A volume/tracer, MOM6 conditional, governed isotope/species ledger","Zero/pure/saline component arms and an independently source-bound stock join",
     "Applied fluxes, before/after state and double-entry agree within frozen errors","Choose composition authority and ratify the supported exact geometry","Conserved material availability and transfer"),
    ("BLOCKED","Cold core properties and a mechanical manufactured shell supply no new matched hot mantle phase or melt values.",
     "Hot matched mineral proportions, melt, chemistry and caloric properties through the mantle path","Mantle and volcanic providers",
     "R13 scoped solids plus validated dry/hydrous experiment or phase model","Matched 40 GPa/1885 K dry comparator and exact hydrous KLB-1 run, then cross-path checks",
     "Match P-T-X, modal fractions, spin/redox, heat and density with uncertainties","Bind phase datasets and admissibility across the path","Melting, crust formation, mineral and volatile pathways"),
    ("BLOCKED","R29 provides same-X cold hcp density and keeps the hot XRD phase onset. Liquid and coexisting hot properties are absent.",
     "Hot phase densities, partition and common Gibbs/caloric reference","Deep density and energy consumer","Same-X Morrison cold comparator and pinned XRD",
     "Pair hot coexisting phase density, composition and caloric observables on common reference",
     "Independent property join on target point, followed by coverage along the full path","Bind Deep canonical composition/EOS authority separately","Core heat, buoyancy and CMB forcing"),
    ("PARTIAL","AMR affine reconstruction is observed. Constant-pressure mode and RHS compatibility fail. Review absolute surface pressure remains conditional.",
     "Absolute atmosphere and mantle pressure fields and CMB geometry","Mantle, ocean and Deep pressure consumers","ASPECT and governed SOURCE/Deep geometry with conditional air support",
     "Resolve AMR null-mode and bind pressure datum to independently measured boundary and CMB geometry",
     "Pass native compatibility and absolute datum at every owned support","Approve physical pressure datum and CMB geometry","Phase boundaries, loads and interfaces"),
    ("PARTIAL","R29 quantifies fixed-profile dry residuals and brackets cap gravity. Remaining full energy and dated forcing have no closed bounds.",
     "Condensate, ice, cap internal energy, fully coupled humid/profile terms and boundary heat/work","Climate, cryosphere and Deep heat",
     "IAPWS, GSW, scoped CoolProp; climate provider conditional","Source-bound dated mapped climate and independent phase/boundary energy budget",
     "All material pressure/enthalpy/inventory contributions and net flux interval carry independent uncertainty","Ratify forcing/scenario and each physical boundary","Energy persistence and climate/phase histories"),
    ("PARTIAL","R22 fixture replay passes. Exo pauses and resumes in a short external window. ASPECT weak traction fails and ocean physical endpoints remain unavailable.",
     "Matched physical heat, work, impulse, mass and chemistry at shared supports","P3 exchange, catchments and coasts",
     "ExoPlaSim scoped restart, ASPECT observer, MOM6 conditional, R22 bookkeeping","One dated interface with independent endpoint inventories and spatial posts",
     "Signed terms, geometry and inventories agree independently within frozen tolerances and reject incompatible exchanges","Ratify actual endpoint support and interface/process law","Explainable causal cross-domain transfers"),
    ("PARTIAL","The verified SOURCE triangles and conditional water reserve still leave unresolved geography and phase.",
     "Owned phase, properties and stock for transitional/unknown material","Geography, soils, water and resource ledgers",
     "SOURCE, dated diagnostics and material/property ledgers","One shoreline/transitional region with disjoint SOURCE cells and independent chemistry and phase stock",
     "Exact disjoint inventory, no duplicate posts, unmapped support explicitly accounted","Bind admissible phase/material authority without forced allocation","Persistent substrate and water/resource ownership")
)


def gate(work, parent):
    r12 = next((REPO.parent/"ARCANA_R6_T0_R12_DELIVERY_NEW01/extracted").iterdir())
    previous = read(parent/"t0_gate.json")
    original = sealed(r12,"code_snapshot/experiments/r6_t0_r6/t0_r_d_gate.json",R12)
    assert sha(original) == previous["original_gate_sha256"]
    assert tuple(read(original)["radial_required"][1:]) == tuple(previous["requirements"])
    fields = ("status","R29_adjudication","missing_quantity","consumer","applicable_provider",
              "minimum_discriminating_experiment","acceptance_criterion","authorial_decision","WORLD_HISTORY_contribution")
    requirements = {
        key:{"R12_evidence":old["R12_evidence"],"R28_evidence":old["R28_evidence"],**dict(zip(fields, row, strict=True))}
        for (key,old),row in zip(previous["requirements"].items(), REQUIREMENTS, strict=True)
    }
    write(work/"t0_gate.json",{**previous,"requirements":requirements,
          "evidence_sha256":{f:sha(work/f"{f}.json") for f in
              ("aspect_1","exo_corrected","mom6","energy","deep","climate","common_support")},
          "independently_admissible_P3_fixture_activities":[
              "R22 shared support and signed-post replay including independent historical queries",
              "SOURCE owned wet/land face mapping and rejection fixtures",
              "R28 manufactured double-entry ledger and independent atmospheric source bounds"],
          "physical_endpoint_admission":"BLOCKED"})


if __name__ == "__main__":
    work=Path(sys.argv[1])
    parent = next((PARENT/"fair-fresh-restore").iterdir())
    deep(work,parent)
    climate(work,parent)
    gate(work,parent)
