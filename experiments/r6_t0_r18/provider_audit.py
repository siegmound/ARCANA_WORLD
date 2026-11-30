"""Reconcile bounded published metadata with R6 climate, ocean and mineral contracts."""
import hashlib
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import checked, digest, load, sealed

R17="09477d2f948da03083306686f5422a0ec572886399444274116f67aca86a13f6"
R16="649fb382d8d37f60a156091a1da2b5a055241e2c6a5fd0881c1c7ae7c68fe235"
NEMO="639c4f5ffb731ccd299f562a58b52824b24b6d46017a50afbac8eea9ff7a6bb1"
BEYER="9cc0c9fafb5e68a27b98824c452114565e9328358a19d6de58a9548b656a77e9"


def climate(out, r17, custody):
    frozen=load(REPO/"R6_BIOME4_PRODUCTION_INPUT_CONTRACT.json")
    cache=load(REPO/"R5_17_B7_A3F2_P7S_CANONICAL_CLIMATE_ACQUISITION_MANIFEST.json")
    endpoint=load(REPO/"R5_17_B7_A3F2_P7S_HISTORICAL_DRIVER_RECOVERY_ADJUDICATION.json")
    checked(out/"beyer_source_metadata.json",BEYER)
    metadata_path=out/"beyer_variables_sample.json"
    if not metadata_path.exists():
        metadata_path=out/"beyer_variables.json"
    metadata=load(metadata_path)
    axes=[["time"],["month"],["latitude"],["longitude"]]
    clouds=metadata["variables"]["cloudiness"]
    cloud_ok=(clouds["attrs"]=={"units":"percent","long_name":"monthly mean cloudiness"}
              and clouds["dimensions"]==axes and metadata["variables"]["month"]["coordinates"]==list(range(1,13)))
    if not cloud_ok:
        raise ValueError("BEYER_CLOUD_SCHEMA")
    historic=frozen["runtime"]
    p7c=load(sealed(r17,"provider_runs/climate/result.json",R17))
    if p7c["age_ka"]!=120 or p7c["forcing_future_ARCANA"]:
        raise ValueError("P7C_SCOPE")
    runtime=out/"private_biome4/build_fair/biome4"
    report=out/"biome4_runtime.sha256"
    binaries=report.read_text().splitlines()
    expected=binaries[0].split()[0]
    checked(runtime,expected)
    original=historic["executable_sha256"]
    if "not found" in (out/"biome4_linkage.log").read_text():
        raise ValueError("BIOME4_RUNTIME_LINKAGE")
    ages=set(metadata["variables"]["time"]["coordinates"])
    rows=[]
    for row in frozen["anchor_coverage_matrix"]:
        age=row["age_ka"]
        native=age<=120 and -1000*age in ages
        rows.append(dict(age_ka=age, monthly_temperature=row["monthly_temperature"],
            monthly_precipitation=row["monthly_precipitation"], cloud=("HISTORICAL_NATIVE_PERCENT_SCHEMA_VERIFIED" if native else row["sunshine_or_cloud"]),
            sun=("100-minus-cloud permitted on matched input with per-cell range/mask quality checks" if native else "UNKNOWN"),
            beyer_native_exact_time_coordinate=native, co2=row["co2"], elevation=row["elevation"],
            minimum_temperature="DIRECT_UNKNOWN; frozen BIOME4 coldest-month derived option remains conditional on complete monthly inputs",
            WHC=row["soil"], Ksat=row["soil"], dz_cm=[5,10,15,30,40,100],
            mask_and_support="Full-grid climate/soil/source mask and coordinate agreement not established",
            eligible=False))
    return dict(eligible_anchors=0, anchor_count=len(rows), anchors=rows, production_runs=0,
        runtime=dict(status="REBUILT_PINNED_SOURCE_DISTINCT_FAIR_BINARY", version=historic["model_identity"],
            source_commit=historic["source_commit"], historical_sha256=original, FAIR_sha256=expected,
            historical_binary_recovered=expected==original, bytes=runtime.stat().st_size,
            linker=audit_linkage(out/"biome4_linkage.log"), production_authorized=False, test_execution_count=0),
        archive_inventory={"prior_cache_root":cache["external_root"],
                           "expected_files":[row["local_relative_path"] for row in cache["files"]],
                           "inspected":custody},
        Beyer=dict(schema="VERIFIED_NATIVE_METADATA",license=metadata["license"],doi=metadata["dataset_doi"],
                   cloud=clouds, bytes_fetched=metadata["transferred_bytes"], raw_payload_size=metadata["size_bytes"],
                   example=metadata.get("coupon"), source_digest=BEYER, native_axis_unit_labels_swapped=True,
                   full_payload_digest_checked=False, full_grid_join=False),
        P7C=p7c, P7S={"governed_0ka_profile_count":endpoint["endpoint_proof"]["complete_profiles"],
                       "held_out_split":endpoint["endpoint_proof"]["held_out_split"],
                       "payload_status":"No governed six-layer point arrays found in inspected FAIR custody",
                       "evidence":"R5_17_B7_A3F2_P7S_HISTORICAL_DRIVER_RECOVERY_ADJUDICATION.json",
                       "reuse":"Preserve cohort evidence and historical unknown masks; never fill inaccessible arrays."},
        scope="Terrestrial historical datasets are external analogues; no physical ARCANA forcing admitted.")


def audit_linkage(path):
    return [line.strip().split()[0] for line in path.read_text().splitlines() if "=>" in line]


def ocean(out,r16):
    namelist=out/"nemo_namelist_ref.txt"
    checked(namelist,NEMO)
    options={"namdom":["rn_Dt","ln_linssh"],"namcfg":["ln_read_cfg","cn_domcfg"],
       "namtsd":["ln_tsd_init","sn_tem","sn_sal"],"namsbc_flx":["sn_utau","sn_vtau","sn_qtot","sn_qsr","sn_emp"],
       "namlbc":["rn_shlat"],"nambbc":["ln_trabbc","nn_geoflx","sn_qgh"],"nameos":["ln_teos10"],
       "namzdf":["ln_zdftke","ln_zdfgls"]}
    text=namelist.read_text()
    verified={}
    for block, keys in options.items():
        lines=re.search(rf"^&{block}\b.*?^/",text,re.M|re.S)
        if lines is None or any(not re.search(rf"\b{key}\s*=",lines[0]) for key in keys):
            raise ValueError(f"NEMO_TERMS:{block}")
        verified[block]=keys
    inverse=load(sealed(r16,"bindings_final/gsw/result.json",R16))
    return dict(candidate="Marine NEMO v4.2.0",verdict="EXISTING_ENGINE_INPUT_AUTHORITIES_UNBOUND",namelist_sha256=NEMO,
        upstream="https://forge.nemo-ocean.eu/nemo/nemo/-/blob/4.2.0/cfgs/SHARED/namelist_ref",
        verified_config_keys=verified, needs=["SOURCE bathymetry, latitude/longitude and land/wet mask",
            "metric and vertical layer definitions, datum, solver time cadence",
            "governed initial temperature/salinity, velocity and sea level",
            "wind stress and surface heat and freshwater flux, plus governed coast/open boundary conditions when regionally nested",
            "sea ice and runoff if active, vertical mixing, bottom thermal/geothermal boundary"],
        handoff_to_GSW="Preserve explicit temperature kind, use TEOS-10 pressure-conserving conversion from model Conservative Temperature to in-situ temperature; require all wet cell volumes, pressure and matching epoch.",
        frozen_cases={row["case"]:{"liquid_water_kg":row["liquid_water_kg"],"solutes_kg":row["solutes_kg"]} for row in inverse["cases"]},
        GDH1_reapplied=False, new_GSW_solves=0, terrestrial_salinity_imported=False, model_runs=0)


def thermo(out,r16,r17):
    historical=load(sealed(r16,"thermo.json",R16))
    previous=load(sealed(r17,"audit.json",R17))["thermo"]
    for key in ("chen","song"):
        if not (out/f"{key}_supplement.log").is_file():
            raise ValueError("SUPPLEMENT_ACQUISITION_TRACE")
    return dict(status="UNBOUNDED",primary_sources={
        "Chen":{"doi":"https://doi.org/10.1029/2025GL121527","supplement":"Publisher S1 denied HTTP 403",
                "observations":"Four nominal 13 GPa observations remain pinned to R16",
                "water":"Methods specify exclusion of H2O from the reported product mass balance. Exact water in the phases cannot be inferred.",
                "redox_and_charge":"Full run-specific charge, redox and calibration at 13 GPa remain unbound."},
        "Song":{"doi":previous["Song"]["source"],"supplement":"Tried small publisher supplementary endpoint, HTTP 404",
                "blocking":"No authenticated new charge/redox table or exact normalized observations for 3–6 GPa."}},
        preserved={"Chen":[r["run"] for r in historical["Chen"]],"BurnMan":historical["BurnMan"],
                   "MAGEMin":"R16 installed eligibility retained","Perple_X":"R16 installed eligibility retained"},
        no_repeat_preflight=True, thermodynamic_solves=0, hot_core="PROPOSED_INACTIVE", M01=0)


if __name__=="__main__":
    out,r16,r17,custody=map(Path,sys.argv[1:])
    report=dict(climate=climate(out,r17,load(custody)),ocean=ocean(out,r16),thermo=thermo(out,r16,r17))
    with (out/"provider_audit.json").open("x") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write("\n")
