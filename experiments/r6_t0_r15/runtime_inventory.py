"""Collect FAIR runtime identities without starting a scientific engine."""
import importlib.metadata as md
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

HERE=Path(__file__).resolve().parent
REPO=HERE.parents[1]
PACKAGES=("BurnMan","gplates","pygplates","fastscapelib","gflex","gsw","geonomics","msprime","tskit","pyslim","petsc4py")
PROGRAMS=("aspect","SHELLS","nemo","slim","meemum","biome4","julia","Rscript")


def identity(path):
    if not path.is_file():
        return None
    with path.open("rb") as f:
        return dict(name=path.name,sha256=hashlib.file_digest(f,"sha256").hexdigest(),bytes=path.stat().st_size)


def metadata(python):
    if not python.is_file():
        return None
    cmd="""import importlib.metadata as m,json,sys
from pathlib import Path
wanted={p.lower() for p in sys.argv[1:]}
out={}
for x in m.distributions():
    name=x.metadata.get('Name','').lower()
    if name not in wanted: continue
    import hashlib
    found={}
    for f in x.files or ():
        if f.name=='METADATA' or f.name=='RECORD' or f.name.lower().startswith(('license','licence')) or f.suffix=='.so':
            p=Path(x.locate_file(f))
            if p.is_file():
                with p.open('rb') as fd: found[str(f)]=hashlib.file_digest(fd,'sha256').hexdigest()
    out[name]={'version':x.version,'license':x.metadata.get('License-Expression') or x.metadata.get('License'),'files':found}
print(json.dumps(out))"""
    return json.loads(subprocess.check_output([str(python),"-c",cmd,*PACKAGES],timeout=30,text=True))


def run(out,base,evidence,gsw):
    envs=Path(sys.executable).parent.parent.parent
    deps={d.name:metadata(d/"bin/python") for d in sorted(envs.glob("arcana-*"))}
    # Run no executable version probes for ASPECT or scientific engines.
    paths={prog:identity(Path(p)) if (p:=shutil.which(prog)) else None for prog in PROGRAMS}
    c=(base/"ARCANA_ASPECT_TOOLS/udocker-state/containers/arcana-aspect-v310").resolve()/"ROOT"
    aspect=c/"home/dealii/aspect"
    cache=aspect/"build/AspectConfig.cmake"
    raw=cache.read_text()
    version=re.search(r'Aspect_VERSION "([^"]+)"',raw)[1]
    petsc=c/"usr/lib/petscdir/petsc3.15/x86_64-linux-gnu-real/include"
    headers=petsc/"petscconf.h"
    libs=c/"usr/lib/x86_64-linux-gnu"
    deals=c/"usr/include/deal.II/base/config.h"
    aspect_files=("include/aspect/geometry_model/interface.h","include/aspect/boundary_velocity/interface.h",
        "include/aspect/boundary_traction/interface.h","include/aspect/simulator_signals.h",
        "source/simulator/core.cc","source/simulator/nullspace.cc","source/simulator/solver.cc")
    s=dict(directory_alias="arcana-aspect-v310",cmake_reported_ASPECT_version=version,
        binary=identity(aspect/"bin/aspect-release"),config=identity(cache),source_and_API={k:identity(aspect/k) for k in aspect_files},
        linked_build_family=dict(petsc_header=identity(headers),petsc_version=[r for r in (petsc/"petscversion.h").read_text().splitlines()
                    if re.match(r"#define PETSC_VERSION_(MAJOR|MINOR|SUBMINOR|RELEASE)\s",r)],
                   petsc_features=[r for r in headers.read_text().splitlines() if re.match(r"#define PETSC_HAVE_(HYPRE|ML|MUMPS|SUPERLU_DIST)\s",r)],
                   deal_config=identity(deals),deal_features=[r for r in deals.read_text().splitlines()
                    if re.match(r"#\s*define (DEAL_II_PACKAGE_VERSION|DEAL_II_WITH_PETSC|DEAL_II_WITH_TRILINOS|DEAL_II_TRILINOS_VERSION_(MAJOR|MINOR|SUBMINOR))\b",r)],
                   hypre=identity(libs/"libHYPRE-2.22.1.so"),petsc=identity(libs/"libpetsc_real.so.3.15")),
        native_runs=0)
    assert s["binary"]["sha256"]=="4068070e47ac1a10b17ebd476d5286d7f22bdf1060f12d8c388b99cf69b263cb"
    thermo=evidence/"R6_THERMO_EXTERNAL_OFFICIAL_NEW02"
    tr=json.loads((thermo/"MANIFEST.json").read_text())
    jpath=Path(tr["julia_bin"])
    jp=Path(tr["julia_project"])
    src=tomllib.loads((thermo/"MAGEMIN_Manifest.toml").read_text())
    installed=identity(jp/"Manifest.toml")
    mg_libs=list(jp.parent.glob("julia_depot_official/artifacts/*/lib/libMAGEMin.so"))
    px=jp.parent/"opt/Perple_X_v7.3.3/Perple_X_v7.3.3_Linux_64_gfortran/bin/meemum"
    executable=identity(px)
    thermal=dict(julia=identity(jpath),magemin_manifest=installed,magemin_binding_match=installed is not None and installed["sha256"]==tr["julia_manifest_sha256"],
                 magemin_packages={k:src["deps"].get(k) for k in ("MAGEMin_C","MAGEMin_jll","NLopt_jll")},
                 magemin_local_depots=[d.name for d in sorted((jp.parent).glob("*depot*")) if d.is_dir()],
                 magemin_jll_runtime=[identity(v) for v in sorted(mg_libs)],
                 perplex_executable=executable,perplex_expected_binary_match=executable is not None and executable["sha256"]==tr["perplex_meemum_sha256"],
                 magemin_prior_fixture=identity(thermo/"MAGEMIN_OFFICIAL.toml"),
                 perplex_expected_executable_sha256=tr["perplex_meemum_sha256"],
                 perplex_database=identity(thermo/"PERPLEX_BL691_MEEMUM/hp62ver.dat"),
                 perplex_solution_model=identity(thermo/"PERPLEX_BL691_MEEMUM/solution_model.dat"),
                 perplex_fixture=identity(thermo/"PERPLEX_BL691_MEEMUM/REPORT.json"),
                 burnman={k:identity(evidence/"R6_P1R2_COMPLETE_PROVIDERS_20261129_NEW01/runtime/burnman-2.1"/k)
                          for k in ("license.txt","burnman/minerals/SLB_2011.py","burnman/eos/slb.py")},M01_runs=0)
    gsw_files={str(f.relative_to(gsw)):identity(f) for f in gsw.rglob("*") if f.is_file() and
               (f.name in ("METADATA","LICENSE","RECORD") or f.suffix==".so")}
    controls={name:identity(REPO/name) for name in ("ARCANA_WORLDSIM_SCIENTIFIC_AUTHORITY_REGISTER.json",
                "ARCANA_EXECUTION_REFERENCE_INDEX.json","src/arcana_worldsim/r6/registry.py",
                "src/arcana_worldsim/scientific_engines/registry.py",
                "experiments/r6_thermo_provider_pilot_v1/pilot.json")}
    with out.open("x") as f:
        json.dump(dict(custody="known FAIR envs/dedicated pins/PATH only",evidence_inputs=controls,
                       packages=deps,executables_on_path=paths,ASPECT=s,thermo=thermal,
                       SHELLS=identity(evidence/"SHELLSET_G2_G3_SMOKE_20261118_01/regional_smoke.exe"),
                       isolated_GSW=gsw_files,physical_engine_executions=0),f,indent=2,allow_nan=False)
        f.write("\n")


if __name__=="__main__":
    run(*(Path(x) for x in sys.argv[1:]))
