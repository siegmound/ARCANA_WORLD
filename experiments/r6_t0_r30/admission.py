"""Reconcile unchanged R12 requirement identities against R30 evidence."""
from pathlib import Path
import sys

from identity import CODE, FAIR, read, sha, write

EVIDENCE={
    "CANON_R_G_SCOPE":("PASS","R12 radius/gravity applies to the R30 atmospheric cap overburden and SOURCE intersection areas.",
        "Bound only the scoped spherical Newtonian reference."),
    "CONSERVATIVE_COMPLETE_ELEMENT_ISOTOPE_VOLATILE_STOCK":("PARTIAL",
        "MOM6 cap sign conventions resolve the two source paths in code. The stand-alone model lacks a bound applied-source implementation; native Exo liquid ocean water mass is absent.",
        "Qualify actual wet-cell geometry and source maker, then compare the independently applied two-component posts with state inventories."),
    "ALL_PATH_MANTLE_LOCAL_PHASE_AND_MELT":("BLOCKED",
        "R30 review confirms exact KLB-1 run composition/water/phase/caloric and exact local dry spin/redox/assemblage joins remain absent.",
        "Acquire exact observed phase products, then bind independent hot mantle data along the path."),
    "ALL_PATH_HOT_CORE_COMPOSITION_EOS":("BLOCKED",
        "Recovered same-X hcp thermal model supplies a local subsolidus comparator in the original pressure range. It leaves 150 GPa coexisting densities, caloric anchor and partition unbound.",
        "Bind hot liquid and solid composition and density observations on the same target and a common Gibbs and caloric reference."),
    "ABSOLUTE_PRESSURE_AND_CMB_GEOMETRY_AUTHORITY":("PARTIAL",
        "R30 proves FE constant pressure and its constraints. Interior coarse/fine physical geometry creates the null defect. Cap base pressure acquires a conditional support bound.",
        "Qualify a source-backed conforming adaptive map, then the absolute pressure datum and physical CMB."),
    "THERMAL_PROFILE_AND_BOUNDARY_SOURCE_AUTHORITY":("PARTIAL",
        "External ExoPlaSim annual temporal continuity, represented flux observations and resolved horizontal candidate geometry add support. Dated radiative forcing and whole-system mass/energy remain unresolved.",
        "Bind dated spectrum and native vertical inventories before climatic simulation, then measure external heat/work and complete state energy on a common reference."),
    "INTERFACE_LAWS_OR_JUSTIFIED_BOUNDED_CLOSURE":("PARTIAL",
        "Homogeneous Q2 weak projection confirms a nonconforming adaptive interface. Independent Exo ocean mass is absent; R22 fixture replay preserves its matched posts.",
        "Bind a common physical face with independent end states, mass, applied heat, momentum and work. Apply predeclared conservation limits."),
    "PRE_D12_NO_DOUBLE_COUNT":("PARTIAL",
        "R30 remaps verified disjoint land/wet SOURCE triangles, preserving unassigned reserves. Transitional material phase and properties remain unknown.",
        "Bind one dated shoreline or frozen support with phase and inventory ownership and verify no duplicate posting.")
}

DOMAINS=(
    ("ASPECT full affine and coarse/fine causality; exact polynomial transfer coupon.",
     "An admissible common curved interface with topology preserved, then physical boundaries and material properties."),
    ("External native temporal continuity and five-day water/energy stage evidence; SOURCE horizontal mapping.",
     "Dated spectrum and radiation, vertical initial conditions and physically complete storage and flux observations."),
    ("Mapped owned land elevations and external scope water bookkeeping.",
     "Dated parent material, physically admissible precipitation/runoff, weathering and transport."),
    ("Same-X subsolidus thermal EOS comparator and separately supported cold density and hot phase onset.",
     "Hot coexisting property joins, exact mantle products and separate Deep authority."),
    ("Dated support infrastructure and retained climate/terrain dependencies.",
     "Admissible regional climate, soil, habitat, connectivity and trait evidence."),
    ("Retained NEMO volume/tracer qualification and source-bound independent MOM6 forcing-path signs.",
     "Native closed physical benchmark and independent land/water/energy interface endpoints."),
    ("Independent resource-history dependency, constituent and double-entry scope preserved.",
     "Dated material owner, physical resource formation, access and biological regeneration."),
    ("Independent demography and civilization queries and upstream resource separation retained.",
     "Qualified environmental/access inputs and independent dated demographic and institutional causal laws."),
)


def main(work):
    old=read(FAIR/"t0_gate.json")
    original=CODE.parent/"r6_t0_r6/t0_r_d_gate.json"
    assert sha(original)==old["original_gate_sha256"]
    assert tuple(read(original)["radial_required"][1:])==tuple(old["requirements"])
    assert old["requirements"].keys()==EVIDENCE.keys()
    rows={}
    for key,(status,evidence,next_experiment) in EVIDENCE.items():
        old_row=old["requirements"][key]
        rows[key]=old_row|{"status":status,"R30_adjudication":evidence,"R30_minimum_consumer_experiment":next_experiment}
    sources=("adaptive","coupon","temporal_annual","temporal_semiannual","budgets","mom6","climate","properties","common_support")
    write(work/"requirements.json",{
        "original_gate_sha256":sha(original),"R29_gate_sha256":sha(FAIR/"t0_gate.json"),
        "requirements":rows,"R30_report_SHA256":{name:sha(work/f"{name}.json") for name in sources},
        "T0_R_D":"CLOSED_1_OF_8","canonical_T0":None,
        "P3_independently_admissible":["R22 manufactured common-support and six rejection replays",
           "Static owned horizontal SOURCE intersection and support rejection",
           "Manufactured volume/tracer and isolated double-entry bookkeeping",
           "Native external climate observation parity and report replay on the matched interval"],
        "physical_P3":"BLOCKED_INDEPENDENT_MATCHED_INVENTORIES_AND_APPLIED_MASS_ENERGY_MOMENTUM_WORK",
        "M01":0,"WORLD_HISTORY_advances":0})
    ref=CODE.parent/"r6_t0_r29/consumer_readiness.json"
    consumers=read(ref)
    for row,(contribution,needed) in zip(consumers["histories"],DOMAINS,strict=True):
        row.update(R30_qualified_scope=contribution,R30_required_physical_join=needed)
    consumers.update(R29_readiness_sha256=sha(ref),
        qualified_temporal_windows={n:read(work/f"temporal_{n}.json")["verdict"]
                                    for n in ("annual","semiannual")},
        distinctions={"history":"Persistent authority and causal provenance",
                      "checkpoint":"Serialized identity only","parity":"Matched native lifecycle for the tested boundary",
                      "budget":"Independent physical storage and applied flux closure",
                      "refinement":"Admitted history with authorized causal replay"})
    write(work/"consumers.json",consumers)


if __name__=="__main__":
    main(Path(sys.argv[1]))
