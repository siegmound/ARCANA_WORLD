"""Build only the new observer against the immutable R27 Gauss-5 core."""
import os
from pathlib import Path
import shutil
import subprocess
import sys

from baseline import HERE,PARENT,R27,read,sha,write

sys.path.insert(0,str(HERE.parent/"r6_t0_r27"))
from aspect_build import PIN,ROOT,TOOLS

OLD=R27/"work/aspect_build"
R28=PARENT/"work/aspect_native_AMR_1"
PROOT=TOOLS/"bin/proot-x86_64-4_8_0"


def container(case,command):
    return [str(PROOT),"-r",str(ROOT),"-b","/dev","-b","/proc",
            "-b",f"{OLD/'aspect'}:/home/dealii/aspect","-b",f"{case}:/mnt","-w","/mnt",
            "/bin/bash","-ec",*command]


def build(case):
    pin=read(OLD/"build_identity.json")
    assert pin["source_commit"]==PIN and sha(OLD/"aspect/source/simulator/introspection.cc")==pin["introspection_sha256"]
    for row in pin["binary"].values():
        assert sha(OLD/row["path_relative_to_build"])==row["sha256"]
    shutil.copyfile(HERE/"amr_observer.cc",case/"observer.cc")
    (case/"CMakeLists.txt").write_text("""cmake_minimum_required(VERSION 3.13)
find_package(Aspect REQUIRED CONFIG PATHS /home/dealii/aspect/build NO_DEFAULT_PATH)
deal_ii_initialize_cached_variables()
project(arcana_r29_amr LANGUAGES CXX)
add_library(arcana_r29_amr SHARED observer.cc)
set(ASPECT_BUILD_DEBUG OFF)
aspect_setup_plugin(arcana_r29_amr)
""")
    subprocess.run(container(case,["cmake -S . -B build -DCMAKE_BUILD_TYPE=Release && cmake --build build --parallel 1"]),
        env=os.environ|{"PROOT_NO_SECCOMP":"1"},check=True)
    artifact=case/"build/libarcana_r29_amr.release.so"
    write(case/"identity.json",{"observer_sha256":sha(artifact),"source_sha256":sha(case/"observer.cc"),
          "core":pin,"qualified_R28_dependencies_receipt_sha256":sha(PARENT/"work/dependencies.json")})


def run(case,ranks):
    assert read(case.parent/"baseline.json")["contract_sha256"]==sha(HERE/"contract.json")
    if ranks!=1 and read(case.parent/"aspect_1.json")["verdict"]!="PASS":
        raise ValueError("Adaptive MPI predecessor gate did not pass")
    prior=read(R28/"CASE_SPEC.json")
    identity=read(case.parent/"aspect_build_amr/identity.json")
    pinned=identity["core"]["binary"]
    for name,row in pinned.items():
        assert sha(OLD/row["path_relative_to_build"])==row["sha256"]
    observer=case.parent/"aspect_build_amr/build/libarcana_r29_amr.release.so"
    assert sha(observer)==identity["observer_sha256"]
    shutil.copyfile(observer,case/observer.name)
    for path in sorted(R28.glob("*.release.so")):
        assert sha(path)==prior["pinned_binaries"].get(path.name,pinned["Q7_observer"]["sha256"])
        shutil.copyfile(path,case/path.name)
    source=(R28/"input.prm").read_text()
    assert sha(R28/"input.prm")==prior["parameter_sha256"]
    assert "set Viscosity parameter             = 3" in source
    source=source.replace("./libarcana_r27_q7.so","./libarcana_r27_q7.so, ./libarcana_r29_amr.so")
    source=source.replace("arcana r27 q7 operator\n","arcana r27 q7 operator, arcana r29 amr\n")
    if ranks>1:
        source=source.replace(", ./libarcana_r23_native.so","")
    (case/"input.prm").write_text(source)
    write(case/"CASE_SPEC.json",prior|{"ranks":ranks,"name":f"R29_AMR_{ranks}",
      "parameter_sha256":sha(case/"input.prm"),"observer_sha256":identity["observer_sha256"]})
    exe="/home/dealii/aspect/"+str(Path(pinned["core"]["path_relative_to_build"]).relative_to("aspect"))
    launcher=container(case,['ldd "$1" > loader.txt && ! grep -q "not found" loader.txt && '
        'exec mpirun --bind-to none --mca pml ob1 --mca btl self,vader '
        '--mca btl_vader_single_copy_mechanism none -np "$2" "$1" input.prm',"r29",exe,str(ranks)])
    os.execve(PROOT,launcher,os.environ|{"PROOT_NO_SECCOMP":"1","ARCANA_G46_MATRIX":"1"})


if __name__=="__main__":
    if sys.argv[1]=="build":
        build(Path.cwd())
    else:
        run(Path.cwd(),int(sys.argv[1]))
