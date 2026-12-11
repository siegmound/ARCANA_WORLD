"""Bind geographic support and map R28 findings onto the original T0 gate."""
import json
from pathlib import Path
import sys
import zipfile
from xml.etree import ElementTree as ET
import hashlib
import re

import numpy as np

from baseline import HERE,PARENT,REPO,read,sha


def cryosphere():
    base=REPO.parent
    geo=next((base/"ARCANA_R6_T0_R11_DELIVERY_NEW01/extracted").iterdir())
    manifest=read(geo/"MANIFEST.json")
    ledger=geo/"geography/triangle_ledger.npz"
    if sha(ledger)!=manifest["files"]["geography/triangle_ledger.npz"]:
        raise ValueError("Sealed SOURCE triangle ledger drift")
    with np.load(ledger) as data:
        land=data["land"].astype(bool)
        wet=data["ocean_elevation_known"].astype(bool)
        angle=data["solid_angle_sr"]
        if not np.all(land^wet):
            raise ValueError("Ambiguous ice-support ownership")
        datasets={"triangle_ledger_sha256":sha(ledger),"wet":{"triangles":int(wet.sum()),
           "parent_cells":int(len(np.unique(data["parent_cell"][wet]))),"solid_angle_sr":float(angle[wet].sum())},
            "land":{"triangles":int(land.sum()),"parent_cells":int(len(np.unique(data["parent_cell"][land]))),
                    "solid_angle_sr":float(angle[land].sum())}}
    r27=read(PARENT/"work/energy.json")
    cases=[]
    for case in r27["rows"]:
        phase=case["saline_freezing"]
        reserve=case["cryosphere_review"]["floating"]["reserved_water_kg"]
        if reserve!=case["cryosphere_review"]["grounded"]["reserved_water_kg"] or (
            reserve!=case["cryosphere_review"]["no_geographic_ice"]["alternative_unresolved_water_reserve_kg"]):
            raise ValueError("Ice reserve mismatch")
        cases.append({"candidate":case["candidate_id"],"ice_water_reserve_kg":reserve,
                      "inherited_global_ocean_surface_freezing_margin_K":
                      phase["liquid_surface_temperature_K"]-phase["freezing_temperature_K"],
                      "floating":{"eligible_mapped_cells":None,"assigned_kg":None},
                      "grounded":{"eligible_mapped_cells":None,"assigned_kg":None},
                      "unresolved_reserve":{"geographic_ice_kg_proposed":0,"water_reserve_kg":reserve,
                        "phase_and_spatial_owner":None,"inventory_owner":"same conditional dossier"}})
    return {"verdict":"BLOCKED_DATED_SPATIAL_COLD_AND_DYNAMIC_SUPPORT","data":datasets,"cases":cases,
      "support_requirements":{"floating":["dated local temperature and horizontal ownership","mixed-layer depth and T/S support",
          "GSW local freezing and brine/solute rejection","positive floe thickness, buoyancy and integrated displacement","air/ice/ocean energy flux and uncertainty"],
        "grounded":["SOURCE bed ownership and elevation","surface and vertical ice temperature with accumulation/melt",
          "ice thickness, bed load and Newtonian potential","runoff destination with phase-consistent heat and mass"],
        "unassigned":"Retain the reserved water with its dossier; leave unknown physical state and geography."},
      "climate_diagnostic_proposal":{"scope":"Dated forcing-to-support diagnostic. Separate review before any provider execution.",
        "forcing":["governed stellar spectrum and luminosity","candidate orbit/rotation and seasonal phase",
          "exact N2/O2/Ar/CO2/H2O stocks","initial candidate sea level, heat and humidity bounds"],
        "geometry":["SOURCE dated land/ocean/elevation and cell IDs","conservative mapping with ownership and uncovered fractions"],
        "radiation":["shortwave and longwave fluxes with cloud and surface albedo","spectral applicability and model error"],
        "vertical_fields":["pressure-coordinate and height","temperature and water vapor through cap","surface Tmin and temperature persistence",
          "mixed-layer temperature/salinity, ice/snow and land precipitation"],
        "uncertainty":["season/forcing and phase brackets","geographic support and mapping error","model and measurement bounds on distance from melting/freezing"],
        "R20_external_aquaplanet":"Method comparison only",
        "execution_authorization":False},"geographic_ice_materialized":False,"climate_runs":0}


def md5(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "md5").hexdigest()


def closest_excel(path):
    with zipfile.ZipFile(path) as book:
        strings=["".join(x.itertext()) for x in ET.fromstring(book.read("xl/sharedStrings.xml"))]
        root=ET.fromstring(book.read("xl/worksheets/sheet1.xml"))
    prefixes=(("B","C","D","E"),("H","I","J","K"),("N","O","P","Q"),
              ("T","U","V","W"),("Z","AA","AB","AC"))
    points=[[] for _ in prefixes]
    for row in root.findall(".//{*}row"):
        if int(row.get("r"))<=2:
            continue
        data={c.get("r"):c.findtext("{*}v") for c in row if c.get("t")!="s"}
        for series, keys in zip(points,prefixes,strict=True):
            cells=[key+row.get("r") for key in keys]
            if all(data.get(key) is not None for key in cells):
                series.append({"cells":cells,"values":[float(data[key]) for key in cells]})
    nearest=[]
    for i,series in enumerate(points):
        item=min(series,key=lambda p:abs(p["values"][0]-40.))
        nearest.append({"run":i+1,"sample":"Fp40" if i<2 else "Fp59","row":item,
                        "columns":["P_GPa","P_std_GPa","V_A3","V_std_A3"],"conditions":"room temperature"})
    return nearest


def deep(work):
    s=work/"sources"
    xrd=s/"core-XRD.zip"
    dry=s/"ferropericlase.xlsx"
    assert md5(xrd)=="482e5f412246e5a9a6142fef78340ec8" and md5(dry)=="53847ba8f768260dd3eea1cad48bfbec"
    p27=read(PARENT/"work/deep.json")
    entries=[]
    with zipfile.ZipFile(xrd) as source:
        for name in sorted(source.namelist()):
            if not (name.startswith("XRD/") and "/XRD_melting.prc/" in name and name.endswith("_ptl.txt")):
                continue
            raw=source.read(name)
            match=re.search(rb"melting_temperature\s*\|\s*1\s*\|\s*([0-9.D+-]+)\s*\+-\s*([0-9.D+-]+)",raw)
            if match:
                t,d=(float(x.replace(b"D",b"e")) for x in match.groups())
                entries.append({"file":name,"temperature_fit_K":t,"fit_uncertainty_K":d,
                                "sha256":hashlib.sha256(raw).hexdigest(),"run_pressure_GPa_from_fit":None})
    [high]=[v for v in entries if v["file"].endswith("/D8P2_ptl.txt")]
    assert abs(high["temperature_fit_K"]-3110)<=5
    return {"core":{"verdict":"PARTIAL_NO_COEXISTING_COMPONENT_DENSITY_OR_CALORIC_REFERENCE",
      "publication":"https://doi.org/10.1029/2026JB034060","data":"https://data.caltech.edu/records/567vt-vmp89",
      "source_bound_point":p27["core_Fe_Ni_Si"]["observed_solidus_GPa"],"solidus_K":3110,"uncertainty_K":60,
      "bulk_atomic_Fractions":{"Fe":.8,"Ni":.1,"Si":.1},"XRD_archive_sha256":sha(xrd),
      "fit_file_consistent_with_report":high,"all_bound_XRD_fits":entries,
      "SMS_archive_sha256":p27["core_Fe_Ni_Si"]["SMS_zip_SHA256"],
      "XRD_export_scope":"Pixel ROI and diffuse scattering fit inputs/outputs. Fits do not supply a common Gibbs/enthalpy reference, coexisting phase weights, liquid density or phase-resolved partition.",
      "composition_of_coexisting_phases":None,"partition":None,"density":None,"caloric":None},
      "dry":{"verdict":"BLOCKED_HOT_MATCH_AT_R13_PHASE_COMPOSITION",
        "published_exact_PV_rows_at_room_temperature":closest_excel(dry),"archive_sha256":sha(dry),
        "data":"https://doi.org/10.6084/m9.figshare.27194055.v1","source_PVT_match":"https://doi.org/10.1016/j.epsl.2010.07.025",
        "secondary_hot_study":"https://doi.org/10.1016/j.epsl.2023.118296",
        "eligibility":"The acquired data are room-temperature Fe-rich measurements. Thermally relevant Komabayashi data have xFe=.19; the 2023 experiments use other temperature windows. R13 phase composition, quantified spin and oxidation, weights and hot PVT are not independently matched.",
        "R13_center_GPa_K":[40,1885],"R13_phase_compositions":p27["dry_ferropericlase"]["R13_phase_composition_and_amount_weights"],
        "BurnMan_comparison":None},
      "hydrous":{"verdict":"BLOCKED_EXACT_KLB1_RUN_JOIN",
        "publication":"https://doi.org/10.1016/j.epsl.2025.119574",
        "point_P_GPa_T_K":[6,1948],"qualifier":"Study comparison is source-bound. Accessible paper gives study-level water and melt ranges; exact run-level Table 1 and independent caloric and redox binding unavailable.",
        "run_water_composition":None,"modal_fractions":None,"phase_water":None,"redox":None,"partition":None,
        "caloric_reference":None,"provider_comparison":None},
      "new_equilibrium_runs":0,"effective_core_active":False,"M01":0}


def gate():
    path=HERE.parent/"r6_t0_r12/receipt.json"
    old=read(path)["T0_R_D"]
    mapping={
      "CANON_R_G_SCOPE":("R12 spherical Newtonian reference retained.",None),
      "CONSERVATIVE_COMPLETE_ELEMENT_ISOTOPE_VOLATILE_STOCK":("Standalone solvent and dissolved coupon; 18 unchanged conditional stock supports.","Complete species/redox/isotope/volatile ownership and physical independent component stocks."),
      "ALL_PATH_MANTLE_LOCAL_PHASE_AND_MELT":("Targeted ferropericlase and KLB-1 source discriminators.","Matched hot P–T–X mineral and hydrous phase fractions with complete properties across path."),
      "ALL_PATH_HOT_CORE_COMPOSITION_EOS":("Verified ternary XRD melting-fit data and R27 primary solidus.","Coexisting compositions, partition, density, common Gibbs reference and caloric observables over the core path."),
      "ABSOLUTE_PRESSURE_AND_CMB_GEOMETRY_AUTHORITY":("ASPECT fixture uses a pressure-nullspace convention; atmospheric virials use conditional absolute pressure.","Candidate absolute atmosphere and physical mantle pressure plus geometry at CMB."),
      "THERMAL_PROFILE_AND_BOUNDARY_SOURCE_AUTHORITY":("Species-weighted dry sensible energy, water-cross virial term and cryosphere support screen.","Spatial temperature, all material residual energy and cap bounds, plus boundary source/flux and continuous planetary profile."),
      "INTERFACE_LAWS_OR_JUSTIFIED_BOUNDED_CLOSURE":("Manufactured component posts and R22 interface replay.","Independent physical endpoints and matching heat, work, momentum, mass and chemical exchange."),
      "PRE_D12_NO_DOUBLE_COUNT":("Verified disjoint owned wet/land SOURCE geometry and retained ice reserve.","Bind phase, owner and physical properties of transitional and unknown materials without duplicate stocks.")}
    assert set(mapping)==set(old["scientific_prerequisites"])
    rows={key:{"status":spec["status"],"R12_evidence":spec["evidence"],"R28_evidence":mapping[key][0],
               "minimum_remaining":mapping[key][1]} for key,spec in old["scientific_prerequisites"].items()}
    assert len(rows)==8 and sum(r["status"]=="PASS" for r in rows.values())==1
    return {"original_gate_sha256":old["original_T0_R_D_sha256"],"R12_receipt_sha256":sha(path),"requirements":rows,
            "T0_R_D":"CLOSED_1_OF_8","T0_selected":None,"physical_P3":"BLOCKED","canonical":False}


if __name__=="__main__":
    work=Path(sys.argv[1])
    for name,evidence in (("cryosphere",cryosphere()),("deep",deep(work)),("t0_gate",gate())):
        with (work/f"{name}.json").open("x") as stream:
            json.dump(evidence,stream,indent=2,allow_nan=False)
            stream.write("\n")
