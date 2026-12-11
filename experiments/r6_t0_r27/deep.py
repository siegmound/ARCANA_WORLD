"""Bind only source-supported Deep property measurements to R27 applicability."""
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

from nemo_column import digest


def audit(work):
    base = work.parents[1]
    matches = list((base / "ARCANA_R6_T0_R13_DELIVERY_NEW01/extracted").glob("*/resume/reduced.json"))
    [r13] = matches
    parent = json.loads(r13.parents[1].joinpath("MANIFEST.json").read_text())
    if digest(r13) != parent["files"]["resume/reduced.json"]:
        raise ValueError("R13 comparison bytes drift")
    rows = []
    for row in json.loads(r13.read_text())["candidates"]:
        phases = row["center"]["phases"]
        [fp] = [p for p in phases if p["name"] == "ferropericlase"]
        if fp["endmember_indices"] != [0, 1]:
            raise ValueError("Ferropericlase endmember drift")
        mg, fe = fp["amounts"]
        rows.append({"case": row["case"], "x_Fe": fe/(mg+fe),
                     "amount_over_sum_assemblage_endmember_amounts": (mg+fe)/sum(sum(p["amounts"]) for p in phases)})
    sms = work / "deep_sources/SMS.zip"
    checksum = "5e4bf5b49e51a3b53ee23a92cc1bdac6"
    if hashlib.md5(sms.read_bytes(), usedforsecurity=False).hexdigest() != checksum:
        raise ValueError("CaltechDATA SMS failed publisher checksum")
    fits = {}
    with zipfile.ZipFile(sms) as data:
        for name in sorted(data.namelist()):
            if not (name.startswith("SMS/") and name.endswith("_ptl.txt")):
                continue
            entry = data.read(name)
            match = re.search(rb"melting_temperature\s*\|\s*1\s*\|\s*([0-9.D+-]+)\s*\+-\s*([0-9.D+-]+)", entry)
            fit, fit_error = (float(item.replace(b"D", b"e")) for item in match.groups())
            fits[name] = {"fit_temperature_K": fit, "fit_uncertainty_K": fit_error,
                          "SHA256": hashlib.sha256(entry).hexdigest(), "pressure_binding": None}
    return {
        "dry_ferropericlase": {
            "publication": "https://doi.org/10.1016/j.epsl.2010.07.025",
            "source_material": {"Mg": .81, "Fe": .19, "O": 1.},
            "source_measured_ambient_unit_cell_volume_A3": [76.24, .04],
            "source_high_T_range_K": [1600, 1900], "source_high_T_crossover_GPa": [63, 96],
            "R13_center_GPa_K": [40, 1885], "R13_parent_reduced_SHA256": digest(r13),
            "R13_phase_composition_and_amount_weights": rows,
            "near_center_measured_PVT_row": None, "both_phase_composition_matched": False,
            "spin_note": "40 GPa at high T is below the study's volume crossover; no independent matching spin fraction in the R13 center record.",
            "verdict": "BLOCKED_EXACT_PVT_AND_PHASE_MATCH",
            "reason": "Table 1 is referenced by the accessible publication preview; an exact high-temperature volume row could not be verified. The published 0.19 Fe mole fraction differs from the retained R13 ferropericlase compositions."},
        "hydrous_KLB_1": {
            "publication": "https://doi.org/10.1016/j.epsl.2025.119574",
            "reported_melt_comparison_pressure_GPa": 6, "reported_melt_comparison_temperature_K": 1948,
            "starting_material": "Natural KLB-1, addition from Mg(OH)2",
            "study_starting_water_wt_pct": [.1, .5], "run_specific_water_wt_pct": None,
            "run_specific_modal_phase_fractions": None, "phase_water_partition": None,
            "run_redox": None, "run_caloric": None,
            "verdict": "BLOCKED_EXACT_RUN_JOIN",
            "reason": "The accessible report binds P and T for the stated melt comparison and refers to Table 1 for the run products. The study melt percentages and both starting water contents cannot be assigned uniquely to that run."},
        "core_Fe_Ni_Si": {
            "publication": "https://doi.org/10.1029/2026JB034060",
            "dataset": "https://data.caltech.edu/records/567vt-vmp89",
            "observed_solidus_GPa": 150, "observed_solidus_K": 3110, "observed_solidus_uncertainty_K": 60,
            "pressure_uncertainty_GPa_in_accessible_abstract": None,
            "detection": "Paper joins Mössbauer hyperfine collapse and XRD diffuse scattering in its overall solidus method.",
            "bulk_atomic_fraction": {"Fe": .8, "Ni": .1, "Si": .1},
            "SMS_zip_publisher_MD5": checksum, "SMS_zip_SHA256": digest(sms), "SMS_fits": fits,
            "coexisting_phase_compositions": None, "common_Gibbs_reference": None, "caloric": None,
            "verdict": "PARTIAL_PASS_SOLIDUS_POINT_CORE_EOS_BLOCKED",
            "reason": "The primary publication directly states the 150 GPa point; the separately archived SMS fits retain their own unfused run identities. The solidus does not determine partition, a common Gibbs reference, density or phase enthalpy."},
        "canonical": False, "effective_core_active": False, "new_equilibrium_runs": 0, "M01": 0}


if __name__ == "__main__":
    work, target = map(Path, sys.argv[1:])
    report = audit(work)
    with target.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
