"""Advance source-bound MOM6 and T0 property preflights."""
from math import exp, expm1, pi
from pathlib import Path
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

from scipy.integrate import quad
from scipy.optimize import brentq

from identity import FAIR, PARENT, REPO, read, sha, write

MOM_PIN="0400ee402bd428c4b91a802801c1ee6973c059ff"
SUP_SHA="66cab1bd91955b7f9fdc4f1555b2f53a23fac2da428538dac028488c46fde43f"


def mom6():
    old=read(FAIR/"mom6.json")
    base=PARENT/"work/mom6-source"
    root=base/f"MOM6-{MOM_PIN}"
    assert sha(base/"MOM6-source.tar.gz")==old["source_archive_sha256"]
    anchors={
        "config_src/drivers/solo_driver/MOM_surface_forcing.F90":('trim(CS%buoy_config) == "USER"',"call USER_buoyancy_forcing("),
        "config_src/drivers/solo_driver/user_surface_forcing.F90":("User forcing routine called without modification.","fluxes%lprec(i,j) = 0.0"),
        "config_src/drivers/FMS_cap/MOM_surface_forcing_gfdl.F90":("IOB%lprec(","- kg_m2_s_conversion*IOB%salt_flux","fluxes%salt_flux_in(i,j) ="),
        "config_src/drivers/nuopc_cap/mom_surface_forcing_nuopc.F90":("IOB%lprec(","+ kg_m2_s_conversion*IOB%salt_flux","fluxes%salt_flux_in(i,j) ="),
        "src/core/MOM_forcing_type.F90":("fluxes%lprec(i,j)","netMassInOut(i) = netMassInOut(i) + dt","net_salt(i) = (scale * dt"),
        "src/initialization/MOM_grid_initialize.F90":("G%mask2dCu(I,j) = G%mask2dT(i,j) * G%mask2dT(i+1,j)",
           "G%mask2dCv(i,J) = G%mask2dT(i,j) * G%mask2dT(i,j+1)","if (OBC_dir_u(I,j) > 0)"),
        "src/framework/MOM_domains.F90":('if (reentrant(1)) then ! REENTRANT_X','if (reentrant(2)) then ! REENTRANT_Y')
    }
    source={}
    for name,needles in anchors.items():
        path=root/name
        text=path.read_text().splitlines()
        matched=[[i for i,line in enumerate(text,1) if needle in line] for needle in needles]
        assert all(matched),(name,matched)
        source[name]={"sha256":sha(path),"anchor_lines":matched}
    return {"verdict":"BLOCKED_EXACT_RUNTIME_FORCING_AND_CLOSED_TOPOLOGY_JOIN",
        "source_revision":MOM_PIN,"examples_revision":old["example_revision"],"source_paths":source,
        "source_archive_sha256":old["source_archive_sha256"],"license":old["license"],
        "independent_applied_candidate":{
            "FMS":"Liquid precipitation enters with positive sign. Prescribed coupler salt is negated before addition to the applied salt flux.",
            "NUOPC":"Liquid precipitation and prescribed coupler salt both enter with positive signs after conversion.",
            "core":"Applied salt enters total solution mass once in non-Boussinesq mode and the converted bulk-salt flux enters its own tracer budget.",
            "standalone":"Existing USER call slot is wired; unmodified supplied template immediately stops. An isolated prescribed-source implementation or an actual two-channel cap producer plus pinned driver coupling is still missing.",
            "missing_observation":"Exact core post-conversion lprec, salt flux and two independent state inventories before forcing, after forcing and after ALE."},
        "configuration":{"reference":old["scientific_gate"]["actual_example"],
            "closed_face_semantics":"Source products of neighboring wet tracer masks close faces with dry neighbors when OBC is disabled. Neither reentry direction is acceptable as a wall.",
            "minimum_native_closed_topology":None,"bound_candidate_not_executed":{
                "layout_display":"non-reentrant 3x3 with a single center wet owner and dry adjacent faces; alternative only if an exact true one-cell domain is unavailable",
                "horizontal_area_m2":25,"layers_nominal_m":[5,5,5],
                "duration_s":60,"native_geometry_attestation":None,
                "remaining_minimum_test":"Metrics/halo/face closure for actual selected FMS layout, no bound pinned layout proof for 1x1 or masked 3x3."}},
        "target_applied_posts":{name:{"solvent":w,"bulk_salt":s,"total_mass_kg":(w+s)*25*60}
            for name,w,s in (("zero",0,0),("pure",.05,0),("saline",.04825,.00175))},
        "tolerance":"Pending verified compiler arithmetic, realized geometry, active transports and independent applied/source precision.",
        "executions":{"builds":0,"smokes":0,"arms":0},
        "NEMO_A":old["NEMO_A"],"manufactured_ledger":old["manufactured_component_ledger"]}


def supplementary_rows(docx):
    assert sha(docx)==SUP_SHA
    with zipfile.ZipFile(docx) as z:
        root=ET.fromstring(z.read("word/document.xml"))
    tables=root.findall(".//{*}tbl")
    def table(index):
        return [["".join(t.text or "" for t in c.findall(".//{*}t"))
                 for c in r.findall("{*}tc")] for r in tables[index].findall("{*}tr")]
    return table(0),table(1)


def eos_hcp(v0,k0,kp,gamma0,q,theta0):
    atoms=2
    kB=1.380649e-23
    def pressure(volume,temp):
        x=(volume/v0)**(1/3)
        cold=3*k0*(1-x)/x**2*exp(1.5*(kp-1)*(1-x))
        gamma=gamma0*(volume/v0)**q
        theta=theta0*exp((gamma0-gamma)/q)
        def thermal(T):
            z=theta/T
            debye=3/z**3*quad(lambda y:y**3/expm1(y),0,z,epsabs=1e-12)[0]
            return 3*atoms*kB*T*debye
        return cold+gamma*(thermal(temp)-thermal(300))/volume*1.e21
    def density(P,T):
        v=brentq(lambda value:pressure(value,T)-P,.5*v0,1.15*v0)
        mass=atoms*(.8*55.845+.1*58.6934+.1*28.085)*1e-3/6.02214076e23
        return mass/(v*1e-30)
    return density


def properties(work):
    data=read(FAIR/"deep.json")
    docx=work/"property_sources/core-supplement.docx"
    runs,eos=supplementary_rows(docx)
    row=next(row for row in eos if row[0]=="hcp-Fe0.8Ni0.1Si0.1")
    numbers=tuple(map(float,row[1:]))
    assert numbers==(22.6,165.,5.4,2.,1.,417.)
    density=eos_hcp(*numbers)
    p,t=60.,1500.
    model={"temperature_K":t,"pressure_GPa":p,"density_kg_m3":density(p,t),
        "density_300_K_same_table_model_kg_m3":density(p,300),
        "local_volumetric_expansion_per_K":-(density(p,t+1)-density(p,t-1))/(2*density(p,t)),
        "scope":"Subsolidus same-alloy hcp Table S2 EOS reconstruction in original study pressure range. This is a model-derived comparator, with uncertainty unavailable on this join."}
    data["core"]["R30_thermal_authority"]={
        "publication":"https://doi.org/10.1016/j.epsl.2021.117358",
        "supplement_catalog":"https://authors.library.caltech.edu/records/x32q1-pr071",
        "docx_sha256":sha(docx),"hcp_Table_S2_parameters":dict(zip(("V0_A3_two_atoms","K0_GPa","Kprime","gamma0","q","theta_D0_K"),numbers,strict=True)),
        "native_study_pressure_range_GPa":[20,83],"Table_S1_runs":len(runs)-1,
        "load_path_pressure_model_GPa_per_1000_K":2.9,
        "local_reconstruction":model,
        "150_GPa_3110_K_coexistence":"BLOCKED independent liquid/solid density/composition joins, partition and caloric reference; experiment-loading pressure slope is not a thermal EOS extrapolation."}
    data["dry"]["R30"]="R13 target Fe fraction and 40 GPa/1885 K unchanged. No joined phase PVT caloric/spin-redox/activity and modal observation found in pinned studies. BurnMan scoped reduced-model property magnitudes cannot supply an independent missing observed match."
    data["hydrous"]["R30"]={"source":"https://doi.org/10.1016/j.epsl.2025.119574",
        "target":[6,1948],"publisher_identifies_run_table":True,
        "join":"Run product data, phase compositions/water modes and redox/caloric proof remain unbound. Study-wide water range cannot substitute for the exact run.",
        "validated_interpolation":"MAGEMin or Perple_X need qualified run composition, redox and water activity and an independent endpoint set; unavailable for exact benchmark."}
    energy=read(FAIR/"energy.json")
    gravity_path=REPO/"experiments/r6_t0_r12/certificate_CANON_R_G_SCOPE.json"
    gravity=read(gravity_path)
    assert (gravity["gate"],gravity["verdict"])==("CANON_R_G_SCOPE","PASS")
    r,gm=gravity["R_reference_m"],gravity["GM_m3_s2"]
    cap=[{"candidate":x["candidate"],"retained_R29_gravity_J":x["top_cap_gravitational_energy_bound_J"],
        "new_spherical_hydrostatic_cap_base_pressure_Pa":[0.,gm*x["top_cap_mass_kg"]/(4*pi*(r+x["cap_base_altitude_m"])**4)],
        "internal_energy_J":None} for x in energy["rows"]]
    return {"energy":{"verdict":"PARTIAL_CAP_OVERBURDEN_CONSUMER_BOUND_STATIC_TOTAL_BLOCKED",
        "parent_energy_sha256":sha(FAIR/"energy.json"),"R29_dry_fixed_profiles_retained":True,
        "R12_gravity_certificate_sha256":sha(gravity_path),
        "bound":"In spherical radial hydrostatic support dp=GM/(4*pi*r^4)*dm. For fixed identified mass residing at r>=r_base its base overburden is bounded above at r_base. Conditional on R29 capped stock and radial support.",
        "consumer":"Cap overburden diagnostic in the atmospheric datum. Full mixture energy requires common caloric and composition authority.",
        "rows":cap,"missing":["actual cap composition and thermal state","full humid-mixture residual derivatives on common reference",
            "condensate and geographically owned ice","boundary heat and mechanical work"],
        "complete_static_energy":None,"transition_conservation":None},"Deep":data,"M01":0,"effective_core_active":False}


if __name__=="__main__":
    w=Path(sys.argv[1])
    write(w/"properties.json",properties(w))
    write(w/"mom6.json",mom6())
