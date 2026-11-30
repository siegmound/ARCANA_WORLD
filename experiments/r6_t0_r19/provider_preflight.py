"""Reconcile climate engines, ocean inputs, ASPECT extension points and BIOME4 custody."""
import json
from pathlib import Path
import re
import shutil
import sys

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
sys.path.insert(0,str(HERE.parent/"r6_t0_r12"))
from gravity import digest,load,sealed
R18="c9458a47a8a9e54c1b81b48eb5f5c57604bd18e886f7ed05befde3005aaae18c"


def mpi_summary(out,r18):
    rows=[]
    for cells in (62,496):
        for rank in (1,2,4,8):
            reused=(cells,rank)==(496,4)
            base=r18/"solver" if reused else out/"mpi"/f"{cells}_{rank}"
            for name in ("fgmres.mpi","postflight.json","RUN_EXIT.json"):
                if reused:
                    sealed(r18,"solver/"+name,R18)
            report=load(base/"postflight.json")
            supervisor=load(base/"RUN_EXIT.json")
            raw=(base/"fgmres.mpi").read_text()
            def numbers(prefix):
                return [float(s) for s in re.search(rf"^{re.escape(prefix)}\s*(.+)$",raw,re.M)[1].split()]
            rows.append(dict(cells=cells,rank=rank,reused_R18=reused,verdict=report["verdict"],
                residual=report["metrics"]["residual_original"]["value"],
                failed_clauses={k:v["value"] for k,v in report["metrics"].items() if v["verdict"]=="FAIL"},
                iterations=report["solver"]["iterations"],setup_s=report["solver"]["setup_s"],
                probe_and_solve_s=report["solver"]["probe_and_solve_s"],
                PETSc_KSPSolve_event_max_s=float(re.search(r"^KSPSolve\s+\d+\s+\S+\s+(\S+)",raw,re.M)[1]),
                supervised_wall_s=supervisor["wall_s"], peak_pss_bytes=supervisor["peak_aggregate_pss_observed_bytes"],
                total_messages=round(numbers("MPI Messages:")[-1]), total_MPI_message_bytes=round(numbers("MPI Message Lengths:")[-1]),
                MPI_reductions_rank_max=round(numbers("MPI Reductions:")[0]),live_processes=supervisor["remaining"],
                sampled_cpu_affinity=sorted({row["cpu_allowed"] for row in supervisor["per_process_peak_pss_samples"].values()})))
    return {"runs":rows,"native_ASPECT":0,"planetary_scaling_claim":False,
            "timing_scope":"Real elapsed solve phase includes probes. KSPSolve PETSc max includes the solve event and separate diagnostic block calls."}


def inspect_aspect(aspect):
    names=("simulator_signals.h","simulator/assemblers/interface.h","simulator/assemblers/stokes.h")
    files={name:aspect/"include/aspect"/name for name in names}
    if "set_assemblers" not in files["simulator_signals.h"].read_text():
        raise ValueError("ASPECT_SIGNALS_CUSTODY")
    return dict(header_sha256={k:digest(v) for k,v in files.items()}, status="NATIVE_GATE_CLOSED",
       minimum_adapter=["Use set_assemblers to register the cell/face contributors; preserve single-owner face IDs independent of rank.",
        "Use deal.II locally_owned/relevant, AffineConstraints and distributed compress(add) with the same primal/transpose weights.",
        "Bridge the three global rotation amplitudes, gauge and normal trace Q1 to augmented PETSc blocks. Standard Stokes block layout does not contain these DOFs.",
        "Reuse PETSc FGMRES/BoomerAMG after a stable owned/ghost global-DOF map; do not silently substitute Trilinos ML or native boundary flux."],
       missing=[["ABI","Build private ASPECT adapter against pinned deal.II/PETSc/Trilinos and compare source layouts"],
        ["ownership","Native sparse export, remapped DOFs, face partition, pressure datum and transpose reciprocity"],
        ["numerical","Native action and residual against frozen manufactured operator, including the failing 496/1 coefficient case"],
        ["Krylov","Native callback/PC/view compatibility and postflight at authorized rank counts"],
        ["restart","Distinct checkpoint contract for atlas, owner/data/gauge and ABI"],
        ["physical","Admitted 3D properties, P2, PRE/D12, G43 and work/absolute traction laws"]],
       references=["docs/arcana/R6_G49_PRIVATE_DISTRIBUTED_ASPECT_PLAN_20261129.md",
                   "https://aspect.geodynamics.org/doc/doxygen/structaspect_1_1SimulatorSignals.html"],
       native_executions=0,restart_executions=0)


def climate(out):
    exo=load(out/"exoplasim_metadata.json")
    exo_dist=next(row for row in exo["urls"] if row["packagetype"]=="sdist")
    cgenie=(out/"cgenie_git.txt").read_text().split()[0]
    nemo=[line.split()[0] for line in (out/"nemo_git.txt").read_text().splitlines() if line.endswith("^{}")][0]
    history=load(REPO/"R5_17_B7_A3F2_P7S_HISTORICAL_CLIMATE_PROVIDER_ADJUDICATION.json")
    historical=[name for name in history["candidates"]]
    return dict(legacy={"authority":historical,"actual_executables":{name:shutil.which(name)
          for name in ("plasim","exoplasim","cgenie","nemo","cesm","hadcm3","echam5")},
       "policy":"Historic Krapp/HadCM3, Beyer/HadCM3, CHELSA/TraCE and P7C are Earth reconstructions or analogues. No available governed executable and conditions for ARCANA physical forcing.",
       "archive_refs":["R5_17_B7_A3F2_P7S_HISTORICAL_CLIMATE_PROVIDER_ADJUDICATION.json","R6_BIOME4_PRODUCTION_INPUT_CONTRACT.json"]},
       preferred=["ExoPlaSim 3.4.2 atmospheric envelope and intermediate-complexity forcing candidate",
                  "NEMO Ocean 4.2.0 regional/vertical thermal refinement candidate"],
       candidates={
         "ExoPlaSim":{
            "version":exo["info"]["version"],"license_classifier":next(c for c in exo["info"]["classifiers"] if "License" in c),
            "published_sdist_sha256":exo_dist["digests"]["sha256"],"sdist_locally_verified":False,
            "planet":["radius input uses Earth-radius convention, convert using package normalization","gravity m/s2","rotation period in days",
                     "fixed or Keplerian orbit and stellar W/m2","pressure and gas partial pressure parameters"],
            "surface":"landmap/topomap possible; conservatively remap SOURCE area, topography, wet/land mask, ice/soil support. Adapter not admitted.",
            "state":"Initial pressure and temperatures need authority; track dry species and total water. Slab ocean/mixed-layer temperature is not a resolved vertical CT profile.",
            "outputs":"Temperature, fluxes, precipitation, winds, pressure from regular native output; monthly aggregation requires correct calendar and conservative rate-to-total logic.",
            "grid_clock":"T21 or T42 and supported time step; validate stable CFL, output averages and units in later isolated benchmark.",
            "budget":"Illustrative T42 128×64 × 12 × 8 × 4 bytes = 3145728 bytes per year for eight scalar monthly variables, excluding state, compression and checkpoint. Runtime not measured.",
            "restart":"Native restartfile exists. ABI and species/field/forcing continuity require separate qualification.",
            "closure":"Balance surface + atmosphere energy, radiative TOA and precipitation/evaporation/runoff/storage in SI. No default terrestrial forcing admitted.",
            "coupling":"Use monthly conservative surface forcing to later ocean/hydrology on common support with lineage.",
            "scope":"Grounded API survey. No installation, model runs, or physical initial state.",
            "source":"https://exoplasim.readthedocs.io/en/latest/source/exoplasim.html"},
         "cGENIE.muffin":{
            "version":"v0.9.23","git_commit":cgenie,"license":"MIT upstream repository",
            "planet":"Solar constant and orbital-type forcing configurable; arbitrary radius, gravity and rotation not verified jointly in selected tag.",
            "state":"EMBM atmosphere and GOLDSTEIN 3D ocean. Custom wet grid, bathymetry, masks, columns and tracer restarts require scope binding.",
            "outputs":"Time slices and climate fields available; exact monthly available scales/units and transport record not yet bound.",
            "cost":"Lower-complexity atmosphere; no runtime anticipated as fact and no benchmark.",
            "coupling":"Carbon/biogeochem requires additional elemental tracer authority. Candidate held behind planet and output preflight.",
            "source":"https://doi.org/10.5281/zenodo.4776445"},
         "NEMO_Ocean":{
            "version":"4.2.0","git_commit":nemo,"license":"CeCILL 2.0",
            "role":"Dynamical marine ocean; separate from historical NEMO 2.4.2 genetics.",
            "planet":"Native vertical coordinates and path-dependent Coriolis/geometry must respect SOURCE Newtonian gravity and rotation; custom planetary constants need code/build audit.",
            "state":"Requires CT or potential temperature with explicit EOS mode, salinity/species and eta/velocity; source water and solutes remain frozen.",
            "forcing":"Stress, heat, freshwater, wind, lateral/vertical conditions, radiation and ice/runoff if active. Monthly forcing cannot be silently extrapolated.",
            "outputs":"3D thermal/pressure/volume and surface heat, SSH and mixing via model outputs; bind XIOS or compatible archive and calendar.",
            "cost":"Grid × levels × steps and communications. No FAIR NEMO Ocean solve measured.",
            "restart":"Requires complete tracer/dynamic state, boundary, grid and config dependencies.",
            "closure":"Couple conservative fluxes once. Validate CT/in-situ and pressure conversion with GSW before admission.",
            "source":"https://forge.nemo-ocean.eu/nemo/nemo/-/blob/4.2.0/cfgs/SHARED/namelist_ref"}},
       physical_runs=0,installed_candidates=0)


def biome(out,r18):
    parent=load(sealed(r18,"provider_audit.json",R18))["climate"]
    result=load(out/"beyer_coupon.json")
    old_custody=parent["archive_inventory"]
    expected=[name for name in old_custody["expected_files"]]
    roots=(Path("/mnt/f"),Path("/media"),REPO.parent/"_ARCANA_EXTERNAL_SOURCES",REPO.parent/"ARCANA_WORLD_EVIDENCE")
    names={Path(name).name for name in expected}
    data={str(root):[str(p) for p in root.rglob("*") if p.name in names or
        p.is_file() and any(k in p.name.lower() for k in ("p7s","p7q")) and p.suffix.lower() in {".zip",".zst",".nc",".npz"}]
        for root in roots}
    return dict(runtime=parent["runtime"],custody={"recorded_windows_root":old_custody["prior_cache_root"],
        "FAIR_WSL_F_mounted":roots[0].is_dir(),"matching_payloads_or_archives":data,
        "NOT_ACQUIRED_means":"Historical inventory choices do not certify existence",
        "P7S_preserved":65,"P7S_arrays_recovered":0},
        matrix=[
          {"scope":"historical benchmark","status":"Beyer v3 one native cell × 12 months. Cloud→sunshine coupon verified. P7C external historical. No parity across source/soil full-grid."},
          {"scope":"ARCANA physical T0","status":"Needs independent atmospheric/oceanic forcing, soils/pedogenesis and calibrated WHC/Ksat. Earth observations remain analogues."},
          {"scope":"future ecological production","status":"Requires compatible full-grid checkpoint climate, elevations, native masks, minimum temperature and six-layer soils. Production closed."}],
        fold={"profile_interfaces":"P7S endpoint SoilGrids + HWSD independent crosscheck, HiHydroSoil is derivative. Rosetta pedotransfer only against governed texture, bulk density and water-retention of same support, separately validated against Ksat.",
              "dz_cm":[5,10,15,30,40,100],"native_minimum_temperature":"Beyer metadata annual minimum, separate from monthly mean and frozen BIOME4 fallback semantics."},
        coupon={"file_id":result["file_id"],"transfer_bytes":result["transfer_bytes"],"native_months":12},
        eligible_anchors=0,production_runs=0)


def ocean(out,r18):
    parent=load(sealed(r18,"provider_audit.json",R18))["ocean"]
    conversion=load(out/"gsw_conversion.json")
    return dict(provider=parent["candidate"],frozen_dossiers=len(parent["frozen_cases"]),conversion_samples=len(conversion["samples"]),
        ocean_vertical_temperature={"requires":["native SOURCE wet grid and bathymetry", "initial CT/SA/SSH/velocity", "bounded surface heat and freshwater, geothermal flux and mixing", "pressure and volume at matching epoch"],"status":"UNKNOWN"},
        atmosphere_and_surface={"requires":["dry species inventory and water partition", "gravity and atmosphere mass", "star/orbit, land and ocean thermal boundaries", "energy and hydrological balance"],"status":"UNKNOWN"},
        reported_fluxes={"shortwave_and_net_heat":"W m-2","precipitation_evaporation_runoff":"kg m-2 s-1",
                         "surface_pressure":"Pa absolute","wind":"m s-1 at declared reference height",
                         "stress":"Pa","time_convention":"time-supported flux and area integration required"},
        hydrology={"provider":"Fastscapelib 0.3.0", "topology":"verified refined routing coupon",
                  "physical_flux":"UNKNOWN missing storage, precipitation, infiltration, evaporation, exchange and runoff laws"},
        ice_and_runoff="Require separate authority if active. No terrestrial default.",
        pressure_T_adapter="p=(absolute_Pa−101325)/10000; CT/in-situ exact reciprocal conversion verified on static endpoints",
        scientific_evolution=False)


if __name__=="__main__":
    out,r18,aspect=map(Path,sys.argv[1:])
    report=dict(mpi=mpi_summary(out,r18),aspect=inspect_aspect(aspect),climate=climate(out),biome=biome(out,r18),ocean=ocean(out,r18),
                thermo={"new_Song_Chen_searches":0,"evidence":"R16–R18 retained", "comparisons":"UNBOUNDED",
                        "core_effective":"PROPOSED_INACTIVE","model":"Existing BurnMan scope, MAGEMin/Perple_X accepted only for demonstrably matched cases", "M01":0})
    with (out/"preflight.json").open("x") as stream:
        json.dump(report,stream,indent=2,allow_nan=False)
        stream.write("\n")
