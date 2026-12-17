"""Inject the verified manufactured Q2 trace through the normal boundary callback."""
from pathlib import Path
import os
import shutil
import subprocess
import sys

import numpy as np

from aspect_trace import boundary
from aspect_lift import OUT, PARENT, read, sha, write
from geometry import ENV, OLD, container
from adaptive import isolated, audit as adaptive_audit

R31_BUILD = PARENT.parents[1] / "work/build_adaptive/aspect"
SOURCE_CASE = PARENT / "native_amr_bound_1"
BENCHMARK = OLD/"aspect/benchmarks/hollow_sphere"


def boundary_table(work):
    face, _, _ = boundary()
    groups = sorted({tuple(dofs) for mapping in face.values() for dofs in mapping.values()})
    raw = work/"aspect_corrected_trace.npz"
    proof = read(work/"aspect.json")
    assert proof["verdict"] == "PASS_OFFLINE_ADMISSIBLE_Q2_TRACE" and sha(raw) == proof["raw_sha256"]
    with np.load(raw) as data:
        velocity = dict(zip(data["ids"], data["velocity_m_s"], strict=True))
    state = np.loadtxt(OUT/"G46_s0_r0_STATE.dat")
    state = state[state[:, 0].argsort()]
    rows = []
    for group in groups:
        abc = [state[i, 2:5] for i in group]
        assert np.array_equal(abc[0], abc[1]) and np.array_equal(abc[0], abc[2])
        rows.append([*abc[0], *(velocity[i] for i in group)])
    values = np.asarray(rows)
    distinct = np.unique(values[:, :3], return_inverse=True, axis=0)[1]
    for k in set(distinct):
        assert np.max(np.ptp(values[distinct == k, 3:], axis=0)) < 1e-12
    return values


def build(case):
    values = boundary_table(case.parent)
    unmodified = BENCHMARK/"hollow_sphere.cc"
    text = unmodified.read_text()
    class_marker = "class HollowSphereBoundary : public BoundaryVelocity::Interface<dim>"
    callback = "      return AnalyticSolutions::hollow_sphere_velocity (p, mmm);"
    assert text.count(class_marker) == 1 and text.count(callback) == 1
    text = text.replace(class_marker, class_marker + ", public SimulatorAccess<dim>")
    table = "\n".join("        {" + ", ".join(format(a, ".17g") for a in row) + "}," for row in values)
    replacement = f"""      if (this->get_triangulation().n_global_active_cells() == 187)
        {{
          AssertThrow(mmm == 3., ExcMessage("R33 manufactured trace: unexpected version"));
          static const double trace[][6] = {{
{table}
          }};
          const double *match = nullptr;
          double error_sq = 1e-24;
          for (const auto &row : trace)
            {{
              double dist = 0.;
              for (unsigned int d = 0; d < 3; ++d)
                dist += (p[d]-row[d])*(p[d]-row[d]);
              if (dist < error_sq)
                {{
                  error_sq = dist;
                  match = row;
                }}
            }}
          AssertThrow(match != nullptr, ExcMessage("R33 manufactured trace: unmatched support point"));
          Tensor<1,3> value;
          for (unsigned int d = 0; d < 3; ++d)
            value[d] = match[d+3];
          return value;
        }}
{callback}"""
    text = text.replace(callback, replacement)
    (case/"hollow_sphere.cc").write_text(text)
    shutil.copyfile(BENCHMARK/"CMakeLists.txt", case/"CMakeLists.txt")
    subprocess.run(container(case, ["cmake -S . -B build -DAspect_DIR=/home/dealii/aspect/build "
                                     "-DASPECT_BUILD_DEBUG=OFF -DCMAKE_BUILD_TYPE=Release && cmake --build build --parallel 1"]),
                   env=ENV, check=True)
    artifact = case/"build/libhollow_sphere.release.so"
    assert artifact.is_file()
    write(case/"identity.json", {"driver_sha256": sha(artifact), "isolated_source_sha256": sha(case/"hollow_sphere.cc"),
                                "parent_boundary_source_sha256": sha(unmodified), "table_rows": len(values),
                                "implementation": "Only the benchmark boundary callback on the 187-cell target changes."})


def run(case, ranks):
    work = case.parent
    authority = read(work/"ASPECT_NATIVE_AUTHORITY.json")
    assert ranks in authority["rank_cases"]
    if ranks != 1:
        assert read(work/"aspect_serial.json")["verdict"] == "PASS_SERIAL_ADAPTIVE"
    prior = read(SOURCE_CASE/"CASE_SPEC.json")
    pin = read(R31_BUILD.parent/"identity.json")
    executable = R31_BUILD/pin["core_relative"]
    assert sha(executable) == prior["corrected_binary"] == pin["core_after_sha256"]
    build_dir = work/"build_aspect_trace"
    boundary_plugin = build_dir/"build/libhollow_sphere.release.so"
    artifact = read(build_dir/"identity.json")
    assert sha(boundary_plugin) == artifact["driver_sha256"]
    plugins = {}
    for name, old_sha in prior["plugins"].items():
        extension = name.replace(".so", ".release.so")
        source = SOURCE_CASE/extension
        assert sha(source) == old_sha
        if name == "libhollow_sphere.so":
            source = boundary_plugin
        plugins[name] = sha(source)
        shutil.copyfile(source, case/extension)
    source = SOURCE_CASE/"input.prm"
    assert sha(source) == prior["parameter_sha256"]
    params = source.read_text()
    if ranks != 1:
        params = params.replace(", ./libarcana_r23_native.so", "")
    (case/"input.prm").write_text(params)
    write(case/"CASE_SPEC.json", prior | {"ranks": ranks, "trace_plugin": artifact, "plugins": plugins,
                                        "parameter_sha256": sha(case/"input.prm")})
    in_container = "/home/dealii/aspect/"+pin["core_relative"]
    cmd = isolated(case, R31_BUILD, ['ldd "$1" > loader.txt && ! grep -q "not found" loader.txt && '
        'exec mpirun --bind-to none --mca pml ob1 --mca btl self,vader --mca btl_vader_single_copy_mechanism none '
        '-np "$2" "$1" input.prm', "trace", in_container, str(ranks)])
    os.execve(cmd[0], cmd, ENV | {"ARCANA_G46_MATRIX": "1"})


def audit(work, ranks):
    case = work/f"native_amr_trace_{ranks}"
    report = adaptive_audit(case)
    if ranks == 1:
        state = np.loadtxt(case/"output/G46_s0_r0_STATE.dat")
        state = state[state[:, 0].argsort()]
        with np.load(work/"aspect_corrected_trace.npz") as fitted:
            max_error = float(np.max(abs(state[fitted["ids"], 5]-fitted["velocity_m_s"])))
        assert max_error < 1e-10
        report["independent_native_trace_max_error_m_s"] = max_error
    return report


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "build":
        build(Path.cwd())
    elif action == "run":
        run(Path.cwd(), int(sys.argv[2]))
    else:
        root, ranks = Path(sys.argv[2]), int(sys.argv[3])
        label = "serial" if ranks == 1 else f"mpi_{ranks}"
        write(root/f"aspect_{label}.json", audit(root,ranks))
