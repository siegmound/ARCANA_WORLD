"""Select portable R21 evidence and generate its exact manifest."""
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"r6_t0_r20"))
from launch_exo import sha
from stage_evidence import copy

def main(source, stage):
    stage.mkdir(parents=True)
    for child in sorted(source.iterdir()):
        if child.name == "private_runtime":
            continue
        paths = child.rglob("*") if child.is_dir() else [child]
        for path in paths:
            rel = path.relative_to(source)
            if path.is_file() and not any(p in {"__pycache__", ".cache", ".config"} for p in rel.parts):
                dest = stage/rel
                dest.parent.mkdir(parents=True,exist_ok=True)
                copy(path,dest)
    selected = ["netcdf-c/COPYRIGHT","netcdf-fortran/COPYRIGHT","netcdf-fortran/fortran/CMakeLists.txt",
      "nc_install/lib/libnetcdf.so","ncf_install/lib/libnetcdff.so","ncf_install/include/netcdf.mod",
      "xios2/Licence_CeCILL_V2-en.txt","xios2/arch/arch-ARCANA_FAIR.env","xios2/arch/arch-ARCANA_FAIR.fcm",
      "xios2/arch/arch-ARCANA_FAIR.path","xios2/lib/libxios.a","xios2/bin/xios_server.exe",
      "xios2/src/interface/fortran/idata.F90",
      "nemo/LICENSE","nemo/arch/arch-arcana_r21.fcm","nemo/cfgs/C1D_PAPA/cpp_C1D_PAPA.fcm",
      "nemo/cfgs/PAPA_R21/BLD/bin/nemo.exe","nemo/src/OCE/IOM/iom.F90","nemo/src/OCE/TRA/trasbc.F90"]
    runtime = source/"private_runtime"
    selected += [str(p.relative_to(runtime)) for p in (runtime/"gsw_wheels").glob("*.whl")]
    for rel in selected:
        dest=stage/"toolchain"/rel
        dest.parent.mkdir(parents=True,exist_ok=True)
        copy(runtime/rel,dest)
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.name != "receipt.json":
            dest=stage/"code_snapshot"/path.name
            dest.parent.mkdir(exist_ok=True)
            copy(path,dest)
    files = {str(p.relative_to(stage)):sha(p) for p in sorted(stage.rglob("*")) if p.is_file()}
    (stage/"MANIFEST.json").write_text(json.dumps({"schema":"ARCANA_R6_EVIDENCE_EXACT_SHA256_V1","files":files},
                      indent=2,sort_keys=True)+"\n")

if __name__ == "__main__":
    main(*(Path(x).resolve() for x in sys.argv[1:]))
