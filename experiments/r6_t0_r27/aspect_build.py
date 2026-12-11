"""Build the single scoped Gauss-5 core plus offline Gauss-7 mapped observer."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
TOOLS = REPO.parent / "ARCANA_ASPECT_TOOLS/udocker-state"
ROOT = TOOLS / "containers/arcana-aspect-v310/ROOT"
PIN = "30eb77ee5da186137d436dbad35c6cb3cab64b69"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def build(case):
    source = ROOT / "home/dealii/aspect"
    if subprocess.check_output(["git", "-C", source, "rev-parse", "HEAD"], text=True).strip() != PIN:
        raise ValueError("ASPECT core source drift")
    tree = case / "aspect"
    # Isolated files, with no build products or data written to the parent.
    subprocess.run(["cp", "-a", "--reflink=auto", source, tree], check=True)
    loc = tree / "source/simulator/introspection.cc"
    base_git = subprocess.check_output(["git", "-C", source, "show", "HEAD:source/simulator/introspection.cc"])
    if loc.read_bytes() != base_git:
        raise ValueError("Changed original introspection")
    text = loc.read_text()
    old = "quadratures.velocities = get_gauss_type_quadrature(parameters.stokes_velocity_degree+1);"
    if text.count(old) != 1:
        raise ValueError("Ambiguous native quadrature selector")
    loc.write_text(text.replace(old, "quadratures.velocities = get_gauss_type_quadrature(5);"))
    plugin = case / "observer"
    plugin.mkdir()
    original = REPO / "experiments/r6_thermo_provider_pilot_v1/g46_constrained_gauge_v1/arcana_g46.cc"
    code = original.read_text()
    start = code.index("template<int dim> class G46 :")
    prefix = code[:code.index("namespace aspect {")]
    observer = code[start:].replace("class G46 :", "class R27Q7 :").replace(
        "ASPECT_REGISTER_POSTPROCESSOR(G46,\"arcana g46 operator\"", "ASPECT_REGISTER_POSTPROCESSOR(R27Q7,\"arcana r27 q7 operator\"")
    observer = observer.replace('"G46_s"', '"R27_Q7_s"').replace(
        "const auto &q=intro.quadratures.velocities;", "const QGauss<dim> q(7);")
    if '"R27_Q7_s"' not in observer or "const QGauss<dim> q(7);" not in observer:
        raise ValueError("Unbound independent mapped observer")
    (plugin / "observer.cc").write_text(prefix + "\nnamespace aspect { namespace Postprocess {\n" + observer)
    (plugin / "CMakeLists.txt").write_text("""cmake_minimum_required(VERSION 3.13)
find_package(Aspect REQUIRED CONFIG PATHS /home/dealii/aspect/build NO_DEFAULT_PATH)
deal_ii_initialize_cached_variables()
project(arcana_r27_q7 LANGUAGES CXX)
add_library(arcana_r27_q7 SHARED observer.cc)
set(ASPECT_BUILD_DEBUG OFF)
aspect_setup_plugin(arcana_r27_q7)
""")
    command = [str(TOOLS / "bin/proot-x86_64-4_8_0"), "-r", str(ROOT), "-b", "/dev", "-b", "/proc",
               "-b", f"{tree}:/home/dealii/aspect", "-b", f"{case}:/mnt", "-w", "/mnt", "/bin/bash", "-ec",
               "make -C /home/dealii/aspect/build -j16 aspect.exe.release && "
               "cmake -S /mnt/observer -B /mnt/observer-build -DCMAKE_BUILD_TYPE=Release && "
               "cmake --build /mnt/observer-build --parallel 1"]
    env = os.environ | {"PROOT_NO_SECCOMP": "1"}
    subprocess.run(command, env=env, check=True)
    candidates = [p for p in (tree / "build").glob("**/aspect-release") if p.is_file() and not p.is_symlink()]
    if len(candidates) != 1:
        raise ValueError("Cannot identify the Gauss-5 executable")
    binaries = {"core": candidates[0], "Q7_observer": case / "observer-build/libarcana_r27_q7.release.so"}
    report = {"source_commit": PIN, "source_patch": {"before": old,
        "after": "quadratures.velocities = get_gauss_type_quadrature(5);"},
        "volume_quadrature": 5, "face_quadrature": "unchanged",
              "binary": {k: {"path_relative_to_build": str(p.relative_to(case)), "sha256": sha(p)}
                         for k, p in binaries.items()},
              "observer_source_sha256": sha(plugin / "observer.cc"),
              "introspection_sha256": sha(loc)}
    (case / "build_identity.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    build(Path.cwd())
