"""Bind six candidate ledgers and distinguish independent T0 evidence from admission."""
import json
import math
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import digest,load,sealed

PINS={11:"58b3ad08d1e741b84fbfedd6943f4849862cc8d2d9fec064baf7509e784dcd82",
      12:"f33ab30ea7acf2d5eed811f7858e994f535a0609580195665fd21c568d4dd243",
      13:"470d3aadad2d7d3282dbdce28978885b243bb6963074d2dff23960ac44f73f8d",
      16:"649fb382d8d37f60a156091a1da2b5a055241e2c6a5fd0881c1c7ae7c68fe235"}
NAMES={11:("geography/geography.json",),12:("gravity_certificate.json","ensemble_retry/ensemble.json"),
       13:("wip/surface_retry/surface.json","resume/static_final/static_audit.json"),
       16:("bindings_final/gsw/result.json",)}


def examine(roots):
    entries={rel:sealed(root,rel,PINS[n]) for n,root in zip(PINS,roots,strict=True) for rel in NAMES[n]}
    geo,gravity,ens,surf,stat,gsw=[load(p) for p in entries.values()]
    if gravity["verdict"]!="PASS" or ens["material_admission"] or not stat["history"]["byte_exact"]:
        raise ValueError("T0_AUTHORITY")
    surface={row["case"]:row for row in surf["candidate_cases"]}
    stocks={f'{row["family"]}_{row["variant"]}':row["result"] for row in ens["rows"]}
    if not set(surface)==set(stocks)==set(stat["radiogenic"]):
        raise ValueError("T0_CASE_SET")
    result=[]
    for row in gsw["cases"]:
        key=row["case"]
        local=surface[key]
        allocation=stocks[key]
        radio=stat["radiogenic"][key]
        if (row["liquid_water_kg"]!=local["water_liquid_kg"] or row["solutes_kg"]!=local["solutes_kg"]
                or not allocation["feasible"] or not local["GEOMETRIC_LAND_MASK_preserved"]):
            raise ValueError("T0_CANDIDATE_JOIN")
        if any(owner["initial_daughters_kg"] is not None or owner["transport"] is not None
               for owner in radio["owners"].values()):
            raise ValueError("DAUGHTER_PHYSICAL_ADMISSION")
        global_budget={}
        for element in ("K","U","Th"):
            demand=math.fsum(owner["parent_initial_kg"].get(element,0.) for owner in radio["owners"].values())
            frozen=radio["element_kg_per_kg"][element]*gravity["derived_mass_total_kg"]
            global_budget[element]={"parent_minimum_kg":demand,"entire_element_stock_kg":frozen,
                "signed_gap_kg":demand-frozen,"relative_gap":(demand-frozen)/frozen}
        if not all(global_budget[e]["signed_gap_kg"]>0 for e in ("U","Th")):
            raise ValueError("T0_GLOBAL_STOCK_DIAGNOSTIC_SCOPE")
        result.append(dict(case=key,water_kg=row["liquid_water_kg"],solutes_kg=row["solutes_kg"],
            dry_air_kg=row["air_kg"],element_relative_residual=allocation["element_max_relative"],
            geographical_relative_residual=allocation["geographic_mass_max_relative"],
            owners=list(radio["owners"]),global_budget=global_budget,
            joint_fixed_stock_verdict="FAIL_U_TH_GLOBAL_LOWER_BOUND",joint_T0_element_and_parent_stock_pass=radio["joint_T0_element_and_parent_budget_pass"],
            excess_kg_by_owner={key:owner["initial_parent_excess_over_frozen_element_kg"]
                                for key,owner in radio["owners"].items()
                                if owner["initial_parent_excess_over_frozen_element_kg"]},
            daughters="Conditional decay products only. Initial daughters and uptake/transport UNKNOWN.",
            conditional_T0_ocean_level_m=row["spherical"]["sea_level_m"],
            physical_phase_and_species="UNKNOWN"))
    if len(result)!=6 or not geo["shoreline_interval_open"] or not surf["geometry"]["no_second_GDH1_load"]:
        raise ValueError("T0_SCOPE")
    authorities={name:digest(REPO/name) for name in (
       "docs/arcana/R6_T0_DIFFERENTIATED_P2_P3_AUTHOR_SELECTION_AND_HANDOFF_20261129.md",
       "experiments/r6_t0_r12/gate_status.json",
       "experiments/r6_t0_r12/independent_subsystems.json",
       "R6_T0_B_PANGAEA_LIKE_V2_OCEAN_SURFACE_CLOSURE.json")}
    return dict(authority_files=authorities,sealed_inputs={name:digest(path) for name,path in entries.items()},
        cases=result,CANON_R_G_SCOPE="PASS",T0_R_D={"verified":1,"required":8,"closed":True},
        dependencies=[
          {"product":"radial_thermochemical","must":[ "conserved elements/isotopes/volatiles","all-path mantle and core phase/EOS","absolute pressure, CMB geometry and flux interface","thermal state and PRE/D12 ownership" ],
           "status":"BLOCKED_T0_R_D"},
          {"product":"mechanical_3D","must":["admitted local density, temperature/reology and pressure datum","P2 frame and initial motion","SOURCE PRE/D12 G43 ownership","independent native numerical and boundary qualification"],
           "independent_3D_allowed":["geometry, mesh/masks and traction bookkeeping","local thermal/material properties if separately qualified","frame, source velocity and kinematic support within their authority"],
           "cannot_infer":["global density/reology from incomplete 1D prior","absolute CMB pressure or traction","unsupported or transitional material properties"],
           "status":"CONDITIONAL_INPUTS_ONLY_T0_M"},
          {"product":"thermal","must":["qualified initial local temperature, conductivity and upper/lower flux or temperature","latent heat and phase state where relevant"],
           "currently":["G43 conditional column","radiogenic source arithmetic by owner"],"status":"PARTIAL"},
          {"product":"surface","must":["SOURCE/G43/D12 and original GDH1 lineage","sea datum conserved within mask"],"status":"GEOMETRY_CONDITIONAL"},
          {"product":"ocean","must":["bound wet grid and bathymetry","frozen water/solutes","thermal vertical profile, pressure and hydrology interfaces"],"status":"R16_STATIC_COUPON_ONLY"},
          {"product":"atmosphere","must":["mass/species, energy radiation, gravity and initial state","ocean/land surface partition and flux closure"],"status":"DRY_STATIC_COUPON_ONLY"},
          {"product":"biosphere","must":["eligible climate, soils and masks, species/traits, energy/water/carbon/element budget"],
           "status":"BIOME4_PRODUCTION_CLOSED"},
          {"product":"T0_C","must":["admitted endpoints","resolved vs OneBar disjoint supports","mass, elements, heat/work and traction action/reaction","causal clock and checkpoint"],
           "status":"POINTWISE_ACCOUNTING_ONLY"}],
        independently_certifiable_without_core_EOS=["scoped spherical gravity","geometry and per-owner masks","candidate isotope/element ratios and conditional product counts",
             "static wet/dry inventory numerical closure","thermal material coupon with independent boundaries; authority currently partial"],
        proposed_path={"status":"PROPOSED_INACTIVE","mechanics":"conditional 3D local supported properties independent of radial gate",
             "thermodynamics":"local BurnMan dry solids only within R13 scope; no full core EOS",
             "geochemistry":"retain stock bookkeeping without assigning unknown speciation",
             "melting_and_transitions":"UNBOUNDED at unmatched P-T-X",
             "element_transport":"UNKNOWN until governed boundary flux laws, initial daughters and partition",
             "error_bounds":"Only sealed candidate arithmetic and coupon errors; physical model errors UNBOUNDED.",
             "interface_laws":"Require matched support and dimensional balance; no inferred zero flux."},
        stock_remediation={"status":"PROPOSED_INACTIVE","inference":"For each frozen dossier, summing required parent isotope mass already exceeds total U and Th. Rearrangement among owners cannot close this gap.",
            "condition":"Bind same-epoch elemental and isotope priors or qualify an explicitly changed stock scenario. Do not repair by redistributing owners, clipping or modifying a frozen ledger."},
        physical_admissions=0,Deep="SEPARATE_CANON_AUTHORITY")


if __name__=="__main__":
    out,*paths=map(Path,sys.argv[1:])
    report=examine(paths)
    with out.open("x") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write("\n")
