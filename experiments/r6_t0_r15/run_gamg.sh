#!/usr/bin/env bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
suite="$repo/experiments/r6_t0_r15"
r14="$repo/experiments/r6_t0_r14"
out=$(realpath -m "$1")
saved=$(realpath "$2")
manifest=$(realpath "$3")
scope=${4:-staged}
export ARCANA_GAMG_MODES=${5:-6}
case "$scope" in staged|certify) ;; *) exit 2;; esac
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir "$out" "$out/buildsrc"
src="$out/buildsrc"
"$py" - "$saved" "$manifest" "$repo/experiments/r6_t0_r13/distributed_pc.cc" <<'PY'
import hashlib,json,sys
from pathlib import Path
d,m,s=map(Path,sys.argv[1:])
assert hashlib.sha256(m.read_bytes()).hexdigest()=="470d3aadad2d7d3282dbdce28978885b243bb6963074d2dff23960ac44f73f8d"
for name,sha in json.loads(m.read_text())["files"].items():
    if name.startswith(("wip/pc_retry/blocks/","wip/pc_retry/frozen.petsc")):
        with (d/name.removeprefix("wip/pc_retry/")).open("rb") as f:
            assert hashlib.file_digest(f,"sha256").hexdigest()==sha
assert (d/"buildsrc/solver.cc").read_bytes()==s.read_bytes()
PY
"$py" "$suite/vector_gamg.py" "$saved/buildsrc/solver.cc" "$src/solver.cc" "$src/modes.txt" "$ARCANA_GAMG_MODES"
cp "$suite/vector_gamg.hh" "$r14/bounded_chebyshev.hh" "$repo/experiments/r6_t0_r8/g49/CMakeLists.txt" "$src"
sha256sum "$suite/gamg_contract.json" "$r14/g49_equivalence_proposed.json" > "$out/contracts.sha256"
if [[ "$ARCANA_GAMG_MODES" == 3 ]]; then
    sha256sum "$suite/gamg_retry.json" >> "$out/contracts.sha256"
fi
s=$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")
container=$(realpath "$s/containers/arcana-aspect-v310")/ROOT
sha256sum -c "$saved/runtime.sha" > "$out/runtime.log"
export PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_btl_vader_single_copy_mechanism=none
unset DISPLAY
p=("$s/bin/proot-x86_64-4_8_0" -r "$container" -b /proc -b /dev -b "$src:/tmp" -b "$saved:/mnt" -b "$out:/results" -w /tmp)
timeout -k 5 120 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout -k 5 600 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
if [[ "$scope" == certify ]]; then
    sha256sum "$r14/g49_hierarchy_contract.json" >> "$out/contracts.sha256"
fi
for method in bounded_exact bounded_pressure bounded_rational; do
    for stage in probe solve; do
        label="$method.$stage"
        (
            ulimit -v 2621440
            /usr/bin/time -v timeout -k 5 150 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/mpiexec \
                --bind-to none --nooversubscribe -np 4 /tmp/build/arcana_g49_solver "$method" "/results/$label" "$stage"
        ) > "$out/$label.log" 2>&1
        "$py" - "$out/$label.json" "$stage" "$out/$label.log" <<'PY'
import json,sys
from pathlib import Path
f,stage,log=sys.argv[1:]
x=json.loads(Path(f).read_text())
assert x["positivity_min_sample"]>0 and max(x["symmetry"],x["linearity"])<=1e-10
assert x["aggregate_PSS_KiB"]>0 and "Exit status: 0" in Path(log).read_text()
if stage=="probe":
    assert x["reason"]==x["iterations"]==0
else:
    assert x["reason"]>0 and 0<x["iterations"]<=650 and 0<=x["relative_original_residual"]<=1e-10
PY
        if [[ "$scope" == certify ]]; then exit 0; fi
    done
done
