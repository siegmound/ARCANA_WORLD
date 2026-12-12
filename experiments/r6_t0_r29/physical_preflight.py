"""Audit the pinned mass-coordinate source and standalone fixture boundary."""
import json
from pathlib import Path
import re
import sys

import numpy as np

from baseline import HERE,PARENT,sha,read,write
from restart_audit import equivalence,restart,scalar,record_io

MOM_PIN="0400ee402bd428c4b91a802801c1ee6973c059ff"
EXAMPLES_PIN="79f3394bde74244dc0567cff9a67987d7d5ecf5f"


def mom6(work):
    folder=work/"mom6-source"
    source=folder/f"MOM6-{MOM_PIN}"
    if (folder/"upstream.ref").read_text().split()[0]!=MOM_PIN:
        raise ValueError("MOM6 revision changed")
    anchors={
      "src/core/MOM.F90":("BOUSSINESQ","ALE_remap_tracers","H_to_kg_m2"),
      "src/core/MOM_forcing_type.F90":("netMassInOut(i) = netMassInOut(i) + dt * (scale * fluxes%salt_flux(i,j))","fluxes%lprec(i,j)","net_salt(i) ="),
      "src/diagnostics/MOM_diagnostics.F90":("'masscello'","'masso'","volcello = dp/(rho*g)*area"),
      "config_src/drivers/solo_driver/MOM_surface_forcing.F90":("call data_override(G%Domain, 'rain'","call data_override(G%Domain, 'SSS_restore'"),
      "config_src/drivers/FMS_cap/MOM_surface_forcing_gfdl.F90":("IOB%salt_flux","safe_alloc_ptr(fluxes%salt_flux_in"),
      "LICENSE":("Apache License","Version 2.0"),
      "ac/configure.ac":("Could not find FMS library","Could not find netcdf module"),
    }
    observed={}
    for path,needles in anchors.items():
        path=Path(path)
        lines=(source/path).read_text().splitlines()
        matched={needle:[i for i,line in enumerate(lines,1) if needle in line] for needle in needles}
        if not all(matched.values()):
            raise ValueError(f"Unresolved MOM6 anchor {path}")
        observed[str(path)]={"sha256":sha(source/path),"anchors":matched}
    example=folder/"BML_MOM_input"
    inputs={}
    for k in ("NIGLOBAL","NJGLOBAL","REENTRANT_Y","NK","DT","TOPO_CONFIG"):
        [v]=re.findall(rf"(?m)^{k}\s*=\s*([^!\n]+)",example.read_text())
        inputs[k]=v.strip()
    solo=(source/"config_src/drivers/solo_driver/MOM_surface_forcing.F90").read_text()
    user_driver=(source/"config_src/drivers/solo_driver/user_surface_forcing.F90")
    return {"verdict":"SUITABLE_MASS_COORDINATE_HYPOTHESIS_NATIVE_PREFLIGHT_BLOCKED",
      "source_revision":MOM_PIN,"example_revision":EXAMPLES_PIN,"license":"Apache-2.0",
      "source_archive_sha256":sha(folder/"MOM6-source.tar.gz"),"source":observed,
      "scientific_gate":{"reuse":"NEMO Contract A remains authoritative on its manufactured volume/tracer support. The isolated double-entry ledger qualifies bookkeeping.",
        "specialist":"MOM6 non-Boussinesq height variable is a conserved layer mass per area. Multiply by geometry for solution mass. The conservative bulk reference-salt posting follows h*S and independent salt flux; solvent is the mass remainder without individual ion claims.",
        "property_scope":"TEOS-10 composition authority is required for interpreting S as reference-composition dissolved mass. EOS physical volume is diagnosed via specific volume at native pressure.",
        "applied_flux":"Non-Boussinesq adds salt mass to total mass in the core. Bind pure-water 0.05 kg m^-2 s^-1 and saline solvent 0.04825 plus salt 0.00175 separately, so the total solution and the solute agree without double count.",
        "reference_experiment":"Pinned BATS single-column example is repeated on a 2-by-2 horizontal grid with meridional reentry with 63 levels and a 3600 s timestep.",
        "actual_example":inputs,"example_sha256":sha(example),
        "closed_support":"Exact 25 m2 single-owned wet cell and zero face transport with the pinned solo driver remain unverified. The smallest demonstrated upstream fixture is 2x2 with meridional reentry; replacing its topology requires the corresponding closed-support contract.",
        "salt_source_transport":"FMS and NUOPC caps accept an independent salt flux. The inspected solo data override binds precipitation and restoring; an applicable solo path for independently prescribed non-restoring salt was not source-qualified.",
        "solo_explicit_salt_flux_in_occurrences":solo.casefold().count("salt_flux_in"),
        "user_forcing_sha256":sha(user_driver),
        "build_deps":"MPI Fortran, FMS, NetCDF Fortran and C. Pinned upstream build path reviewed. Local build and smoke stay gated by exact closed support and two applied source channels.",
        "phase_plan":"Freeze raw h, S, area, interfaces and two applied mass channels before flux, immediately after flux and after ALE tracer remap. Recover signed face balances separately."},
      "benchmark_proposal":{"source_mass_kg":{"zero":[0,0],"water":[75,0],"solution":[72.375,2.625]},
         "numerical_pre_run_tolerance":"Pending an admissible configuration, actual kind, applied operations, and reported conditioning.",
         "native_arms":0,"builds":0,"loader_smokes":0},
      "P3":"BLOCKED_PHYSICAL_ENDPOINT_INVENTORIES","NEMO_A":"PASS_R27_CONTRACT_A_VOLUME_TRACER_ONLY",
      "manufactured_component_ledger":"PASS_MANUFACTURED_DOUBLE_ENTRY_ONLY"}


def mixed(work):
    names=("cold_prior_control","cold_corrected_traced","resumed_corrected_control","resumed_corrected_traced")
    runs={k:work/f"exo_mixed_{k}"/"model" for k in names}
    cold=equivalence(runs[names[0]],runs[names[1]])
    trace=equivalence(runs[names[2]],runs[names[3]])
    endpoints={k:restart(run/"plasim_status") for k,run in runs.items()}
    s=endpoints[names[1]]
    resumed=endpoints[names[3]]
    mask=np.frombuffer(s["dls"],"<f8")
    drhs0=np.frombuffer(s["drhs"],"<f8")
    drhs1=np.frombuffer(resumed["drhs"],"<f8")
    if len(mask)!=2048 or not np.array_equal(mask,np.frombuffer(resumed["dls"],"<f8")):
        raise ValueError("Mixed ownership changed")
    wet=mask<.5
    current=runs[names[3]]/"plasim_restart"
    assert 0<wet.sum()<len(wet) and sha(runs[names[1]]/"plasim_status")==sha(current)==sha(runs[names[2]]/"plasim_restart")
    io=record_io(runs[names[3]]/"r26_reads.bin",restart(current))
    ok=all(cold.values()) and all(trace.values()) and not io["mismatched_names"] and np.all(drhs1[wet]==1)
    return {"verdict":"PASS_MIXED_NATIVE_ENDPOINT_AND_COLD_CONTROL_ONLY" if ok else "FAIL",
            "cold_provider_comparison":cold,"corrected_resumed_observational_parity":trace,"typed_read":io,
            "clocks":{k:scalar(v,"nstep") for k,v in endpoints.items()},
            "dry_cells":int((~wet).sum()),"wet_cells":int(wet.sum()),
            "wet_before_after_ranges":[[float(a[wet].min()),float(a[wet].max())] for a in (drhs0,drhs1)],
            "land_before_after_ranges":[[float(a[~wet].min()),float(a[~wet].max())] for a in (drhs0,drhs1)],
            "immediate_mixed_writer":"UNOBSERVED: scoped inner tracer captured step 23200; native mixed cold initialized to its own start clock.",
            "scope":"Two exact cold-start variants and two exact restarted corrected variants. One step each on the same mixed native surface."}


if __name__=="__main__":
    w=Path(sys.argv[1])
    write(w/"mom6.json",mom6(w))
    write(w/"exo_mixed.json",mixed(w))
