"""Use the pinned private R27 core and observers on the ratified R28 fixtures."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from baseline import HERE, PARENT, REPO, read, sha

sys.path.insert(0, str(HERE.parent/"r6_t0_r27"))
from aspect_build import PIN, ROOT, TOOLS


def run(case, fixture, ranks):
    config = read(HERE/"contract.json")["ASPECT"]
    parent_work = PARENT/"work"
    baseline = read(case.parent/"baseline.json")
    if baseline["R28_contract_sha256"] != sha(HERE/"contract.json") or ranks not in config["ranks"]:
        raise ValueError("R28 case gate mismatch")
    if (fixture == "AMR" or ranks > 1):
        predecessors = ["uniform_1"] if ranks == 1 or fixture == "uniform" else ["uniform_1", "AMR_1"]
        for predecessor in predecessors:
            if read(case.parent/f"aspect_{predecessor}.json")["verdict"] != "PASS":
                raise ValueError(f"Unadmitted predecessor {predecessor}")

    build = parent_work/"aspect_build"
    pin = read(build/"build_identity.json")
    tree = build/"aspect"
    if subprocess.check_output(["git", "-C", tree, "rev-parse", "HEAD"], text=True).strip() != PIN:
        raise ValueError("ASPECT source commit mismatch")
    intr = tree/"source/simulator/introspection.cc"
    original = subprocess.check_output(["git", "-C", tree, "show", "HEAD:source/simulator/introspection.cc"], text=True)
    old = "quadratures.velocities = get_gauss_type_quadrature(parameters.stokes_velocity_degree+1);"
    new = "quadratures.velocities = get_gauss_type_quadrature(5);"
    if original.count(old) != 1 or intr.read_text() != original.replace(old, new) or sha(intr) != pin["introspection_sha256"]:
        raise ValueError("R27 source patch mismatch")
    if sha(build/"observer/observer.cc") != pin["observer_source_sha256"]:
        raise ValueError("Q7 observer source mismatch")

    r27_case = parent_work/"aspect_native_launch"
    case_pins = {}
    for key, entry in pin["binary"].items():
        path = build/entry["path_relative_to_build"]
        if sha(path) != entry["sha256"]:
            raise ValueError("R27 binary mismatch")
        case_pins[key] = entry["sha256"]
        if key == "Q7_observer":
            shutil.copyfile(path, case/path.name)
    prior = REPO.parent/"ARCANA_WORLD_EVIDENCE/R6/R6_T0_P1R23_20261210_NEW01"
    known = {Path(p).name: v for p,v in read(prior/"aspect_native_contract.json")["file_hashes"].items()}
    known["libarcana_r23_native.release.so"] = (prior/"aspect_plugin.sha256").read_text().strip()
    for path in r27_case.glob("*.release.so"):
        if path.name == "libarcana_r27_q7.release.so":
            continue
        if sha(path) != known[path.name]:
            raise ValueError(f"Unqualified observer {path.name}")
        case_pins[path.name] = known[path.name]
        shutil.copyfile(path,case/path.name)
    source = (r27_case/"input.prm").read_text()
    if "set Pressure normalization                 = no" not in source or "set Linear solver tolerance = 1e-6" not in source:
        raise ValueError("Gauge or linear threshold drift")

    def change(param, before, after):
        nonlocal source
        source, count = re.subn(rf"(?m)^(\s*set {param}\s*=\s*){re.escape(str(before))}\s*$",
                                rf"\g<1>{after}", source)
        if count != 1:
            raise ValueError(f"Unbound parameter {param}")

    if fixture == "uniform":
        change("Initial global refinement", 1, 2)
    elif fixture == "AMR":
        change("Initial adaptive refinement", 0, 1)
        change("Refinement fraction", 1, config["AMR_refinement_fraction"])
        source, entries = re.subn(r"(?m)^(\s*set Strategy\s*=).*$",
                                  r"\g<1> strain rate", source)
        if entries != 1:
            raise ValueError("Marking selector drift")
    else:
        raise ValueError("Unknown fixture")
    if ranks > 1:
        # The R23 live observer is explicitly serial. G45/G46/Q7 emit
        # owned contributions on every rank.
        source = source.replace(", ./libarcana_r23_native.so", "")
    (case/"input.prm").write_text(source)
    (case/"CASE_SPEC.json").write_text(json.dumps({"name": f"R28_{fixture}_{ranks}", "family":"analytic",
        "ranks": ranks, "base_refinement": 2 if fixture == "uniform" else 1, "adaptive_cycles": int(fixture=="AMR"),
        "synthetic_time": int(fixture=="AMR"), "gauge":"no datum", "pinned_binaries":case_pins,
        "parameter_sha256":sha(case/"input.prm")}, indent=2)+"\n")
    proot = TOOLS/"bin/proot-x86_64-4_8_0"
    exe = "/home/dealii/aspect/" + str(Path(pin["binary"]["core"]["path_relative_to_build"]).relative_to("aspect"))
    launcher = [str(proot), "-r", str(ROOT), "-b", "/dev", "-b", "/proc",
                "-b", f"{tree}:/home/dealii/aspect", "-b", f"{case}:/mnt", "-w", "/mnt", "/bin/bash", "-ec",
                'ldd "$1" > loader.txt && ! grep -q "not found" loader.txt && '
                'cmp loader_expected.libs <(awk \'NF {print $1, $2, $3}\' loader.txt) && '
                'exec mpirun --bind-to none --mca pml ob1 --mca btl self,vader '
                '--mca btl_vader_single_copy_mechanism none -np "$2" "$1" input.prm', "arcana",exe,str(ranks)]
    expected = (r27_case/"loader.txt").read_text().splitlines()
    (case/"loader_expected.libs").write_text("".join(" ".join(line.split()[:3])+"\n" for line in expected if line.split()))
    # Keep logical dependency names and resolved library paths, normalizing ASLR addresses.
    (case/"loader_expected.libs").write_text("".join(" ".join(t for t in line.split()[:3] if not t.startswith("(0x"))+"\n"
                                                     for line in expected if line.split()))
    launcher[-4] = launcher[-4].replace("NF {print $1, $2, $3}", 'NF {for(i=1;i<=3 && i<=NF && $i !~ /^\\(0x/; i++) printf "%s%s", (i==1?"":" "), $i; print ""}')
    os.execve(proot, launcher, os.environ | {"PROOT_NO_SECCOMP":"1","ARCANA_G46_MATRIX":"1"})


if __name__ == "__main__":
    run(Path.cwd(), sys.argv[1], int(sys.argv[2]))
