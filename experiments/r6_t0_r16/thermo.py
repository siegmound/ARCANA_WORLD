"""Audit the experimental observations and locally installed phase models."""
import hashlib
import json
from pathlib import Path
import re
from statistics import mean, stdev
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "r6_t0_r12"))
from gravity import sealed

PIN = json.loads((HERE / "thermo_contract.json").read_text())
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def compare(workbook, r15, installed):
    if sha(workbook) != PIN["workbook_sha256"]:
        raise ValueError("EPMA_IDENTITY")
    r15_hash = json.loads((HERE / "contract.json").read_text())["R15_manifest"]
    prior = json.loads(sealed(r15, "runtime_inventory_final.json", r15_hash).read_text())["thermo"]
    custodian = json.loads((installed / "MANIFEST.json").read_text())
    project = Path(custodian["julia_project"])
    magemin = project.parent
    package, = (magemin / "julia_depot_official/packages/MAGEMin_C").glob("*/julia/database_registry.jl")
    docs = package.parent.parent / "docs/src/database.md"
    official = installed / "PERPLEX_BL691_MEEMUM"
    libraries = list(magemin.glob("julia_depot_official/artifacts/*/lib/libMAGEMin.so"))
    paths = (project / "Manifest.toml", *libraries, official / "hp62ver.dat", official / "solution_model.dat",
             magemin / "opt/Perple_X_v7.3.3/Perple_X_v7.3.3_Linux_64_gfortran/bin/meemum")
    expected = (prior["magemin_manifest"], *prior["magemin_jll_runtime"], prior["perplex_database"],
                prior["perplex_solution_model"], prior["perplex_executable"])
    for path, descriptor in zip(paths, expected, strict=True):
        if sha(path) != descriptor["sha256"]:
            raise ValueError(f"THERMO_RUNTIME_IDENTITY:{path.name}")
    available = docs.read_text()
    models = (official / "solution_model.dat").read_text()
    liquid = re.search(r"^Melt\(JH\).*?end_of_model", models, re.M | re.S)[0]
    if not all(key in available for key in ("Ultramafic (um)", "Igneous (ig)", "Mantle (sb11)", "wadsleyite")):
        raise ValueError("MAGEMIN_DATABASE_INVENTORY")
    if re.search(r"\bh2o", liquid, re.I) or "melt(G)" not in models:
        raise ValueError("PERPLEX_LIQUID_INVENTORY")

    source_points = []
    masses = PIN["oxide_molar_masses_g_mol"]
    with ZipFile(workbook) as archive:
        shared = ["".join(node.itertext()) for node in ET.fromstring(archive.read("xl/sharedStrings.xml")).findall("s:si", NS)]
        for point in PIN["points"]:
            tab = ET.fromstring(archive.read(f"xl/worksheets/sheet{point['sheet']}.xml"))
            ratios = []
            for row in tab.findall(".//s:row", NS):
                columns = {}
                for cell in row:
                    value = cell.find("s:v", NS)
                    if value is not None:
                        column = cell.get("r").rstrip("0123456789")
                        columns[column] = shared[int(value.text)] if cell.get("t") == "s" else value.text
                if re.fullmatch(point["run"] + r"_melt(?:ing)?\d+", columns.get("A", ""), re.I):
                    si, fe, mg = (float(columns[key]) / masses[oxide] for key, oxide in
                                  (("D", "SiO2"), ("I", "FeO"), ("K", "MgO")))
                    ratios.append((fe + mg) / si)
            closure = sum(point["solid_wt_pct"]) + point["melt_wt_pct"][0] - 100.
            if len(ratios) < 2 or abs(closure) > PIN["phase_sum_rounding_wt_pct"]:
                raise ValueError("THERMO_OBSERVATION_CONTRACT")
            source_points.append(dict(**point, phase_total_roundoff_wt_pct=closure,
                                 FeO_sensitivity_wt_pct=abs(point["melt_wt_pct"][0] - point["melt_wt_pct"][1]),
                                 EPMA_Mg_plus_Fe_over_Si=dict(n=len(ratios), mean=mean(ratios), sd=stdev(ratios),
                                                              minimum=min(ratios), maximum=max(ratios))))
    return dict(verdict="OBSERVATIONS_BOUND_PROVIDER_COMPARISON_BLOCKED",
                Chen=source_points, Cpx_and_Grt_out_observed_between_K=[2000, 2100],
                uncertainty="Composition dispersion is within-run EPMA spot dispersion. Four nominal temperatures. Estimated assembly thermal gradient 60 K from reference simulation. 2000 K capsule recovered after blowout.",
                MAGEMin={"ig": "Hydrous melt and required Ol/Cpx/Grt present. No verified coverage at Chen 13 GPa. Song 3–6 GPa is a candidate after exact charge/Fe valence and applicable calibration are bound.",
                         "igd": "Dry liquid. Source peridotite model domain 0.001–6 GPa.",
                         "um": "Hydrous ultramafic solid/fluid without silicate liquid or Ca and Na component closure.",
                         "ume": "Extended ultramafic uses metabasite liquid. No qualified 13 GPa hydrous peridotite calibration.",
                         "mtl_sb11_sb21_sb24": "High-pressure mantle minerals available. No H2O-bearing silicate liquid in these NCFMAS branches.",
                         "registry_sha256": sha(package), "database_docs_sha256": sha(docs), "source_license": "GPL-3.0"},
                Perple_X={"BL691": "Prior metabasite fixture at 0.4 GPa and 1050 K. hp62ver contains h2oL and melt(G) is available. No matched high-P hydrous peridotite calibration.",
                          "Melt(JH)": "The installed model declares 0–60 GPa and lacks a dissolved-water endmember. Mixing it with a separate H2O-bearing phase does not provide hydrous melting.",
                          "license": "Refer to upstream software and separate database terms. Local binaries and model files cited by digest."},
                installed_identities={path.name: item["sha256"] for path, item in zip(paths, expected, strict=True)},
                blocked={"full_element_balance": "UNBOUNDED (bulk/phase volatile and redox closure unavailable)",
                         "predicted_phase_and_melt_fractions": "UNBOUNDED (no qualified exact P-T-X provider join)",
                         "density": "UNBOUNDED at all four exact P-T-X points. Paper cites a reference interval 3450–3500 kg/m³ for hydrous melts near 410 km.",
                         "enthalpy_and_differentials": "UNBOUNDED (no matched experimental measurements)",
                         "transition_prediction": "UNBOUNDED (only experimental brackets and no eligible model)"},
                BurnMan="R13 SLB2011 30 reduced dry-solid points preserved with original uncertainty",
                core="INSUFFICIENT_HOT_MULTICOMPONENT_GIBBS", M01_runs=0, minimized_points=0, transfer_to_ARCANA=False)


if __name__ == "__main__":
    out, *inputs = map(Path, sys.argv[1:])
    evidence = compare(*inputs)
    with out.open("x") as output:
        json.dump(evidence, output, indent=2, allow_nan=False)
