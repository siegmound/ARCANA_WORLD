"""Construct two stock-screened Earth-like initialization candidates for review."""
import json
from pathlib import Path
import sys
import math
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import sealed,load

def main(r20,r12,e):
    base=load(sealed(r20,"T0_inputs.json","fb45e4d0e041d61400c04e596d628eac7999e8a3b13b56de491d3c8d4fb8b3a2"))
    pin=load(HERE.parent/"r6_t0_r14/isotope_contract.json")["R12_manifest"]
    stocks=load(sealed(r12,"ensemble_retry/ensemble.json",pin))
    masses={f'{r["family"]}_{r["variant"]}':r["result"]["allocation_kg_per_kg"] for r in stocks["rows"]}
    radius=6371000.; total=base["canon_R_G"]["M_kg"]
    scenario=[]
    for label,luminosity,co2,q,ice,surface,deep,scale,T0,RH,ice_albedo in (
        ("cool_solar_analogue",1361/(1+.4*.210/4.57),280e-6,.003,.0002,283.,275.,420.,280.,.65,.55),
        ("warm_stellar_sensitivity",1361*.995,1120e-6,.010,.00002,295.,278.,650.,292.,.75,.45)):
        rows=[]
        for row in base["candidates"]:
            c=row["id"]
            dry=row["dry_air_elements_kg"]
            c_pool=masses[c]["mantle"]["C"]*total
            nbg=dry["N"]/.0280134+dry["O"]/.0319988+dry["Ar"]/.039948
            # One CO2 molecule replaces one O2 in mole count; added C comes from a named reserve.
            co2_mol=co2*nbg
            C=co2_mol*.012011
            O=co2_mol*.0319988
            if C>c_pool or O>dry["O"]:
                raise ValueError(f"T0 stock shortfall: {c}")
            gases={"N2_kg":dry["N"],"O2_kg":dry["O"]-O,"Ar_kg":dry["Ar"],"CO2_kg":C+O}
            dry_mass=math.fsum(gases.values())
            vapor=dry_mass*q/(1-q)
            ice_mass=row["liquid_water_kg"]*ice
            liquid=row["liquid_water_kg"]-vapor-ice_mass
            if liquid<=0 or abs((liquid+vapor+ice_mass)/row["liquid_water_kg"]-1)>2e-15:
                raise ValueError("Phase repartition violates same-dossier total water")
            rows.append({"dossier":c,"gas_mass_kg":gases,"dry_mass_kg":dry_mass,"CO2_mol_per_mol":co2,
                "carbon_for_CO2_from_mantle_kg":C,"mantle_carbon_before_kg":c_pool,
                "mantle_carbon_review_balance_kg":c_pool-C,"oxygen_within_atmosphere_kg":O,
                "mass_closure":"N and Ar unchanged; O2 oxygen plus CO2 oxygen equals source O; C debit equals CO2 carbon; all other stocks unchanged",
                "vapor_kg":vapor,"ice_kg":ice_mass,"liquid_kg":liquid,
                "salinity_mass_fraction_from_retained_solutes":row["solutes_kg"]/(row["solutes_kg"]+liquid),
                "pressure_area_proxy_Pa":(dry_mass+vapor)*9.82/(4*math.pi*radius**2)})
        scenario.append({"id":label,"stellar_flux_W_m2_at_1_AU":luminosity,
            "spectrum":"Sunlike G-star shape scaled to the specified integrated flux. Author must select/govern spectral data; current irradiance is a formula reference only.",
            "atm": {"surface_ref_K":T0,"initial_RH_ref":RH,"column_q_target":q,"lapse_K_km":6.5,
                    "requirements":"Hydrostatic moist initialization with saturation cap, native sigma layers and nonlinear pressure/temperature solve; branch if RH and total vapor cannot agree."},
            "ocean":{"temperature_K_formula":"deep_K+(surface_K-deep_K)*exp(-depth_m/scale_m)",
                     "surface_K":surface,"deep_K":deep,"scale_m":scale,"requirements":"Re-integrate TEOS-10 with same water/solute and P(z) before provider input. Independent bathymetry and coastline join; preserve shoreline and wet support."},
            "surface":{"snow_ice_albedo_review":ice_albedo,"ocean_albedo_scheme":"ECHAM-3","land_soil_albedo_review_range":[.15,.25],
                       "requirements":"Use D12 ownership and verified native wet fraction convention; assign ice via admissible freezing and energy ledger."},
            "element_stock_witnesses":rows,"uncertainty":"Scenario values and perturbation brackets for review; missing comparator on ARCANA, physical uncertainty UNBOUNDED",
            "expected_effect":"The warmer/brighter branch raises radiative input and CO2 optical depth, favors vapor and lowers proposed ice mass. Actual climate response requires qualification."})
    report={"baseline":base["authorial_design"],"scenario_selected":None,"physical_authorized":False,
      "scenario_count":len(scenario),"alternatives":scenario,
      "sources":{"bolometric_reference":"Gough 1981 reduced luminosity relation as quoted in Feulner (2012), doi:10.1029/2011RG000375",
       "model":"https://exoplasim.readthedocs.io/en/latest/source/exoplasim.html",
       "ocean":"https://www.teos-10.org/pubs/old_TEOS-10_manuals/TEOS-10_Manual_10th_May_2013.pdf",
       "stocks":"sealed R12 allocation and R20 T0 authority dossier; selection and reservoir transfers proposed only"},
      "review":["Choose stellar age/normalization and spectral data", "Adjudicate CO2 carbon transfer and humidity/condensation",
                "Select correlated atmosphere/ocean/ice proposal only after independent enthalpy/stock/geometry checks",
                "Bind trace gases or retain UNKNOWN; no Earth-future constraint"]}
    with e.open("x") as f:json.dump(report,f,indent=2,allow_nan=False)
if __name__=="__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
