#!/usr/bin/env bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
suite="$repo/experiments/r6_t0_r16"
r15="$repo/experiments/r6_t0_r15"
r14="$repo/experiments/r6_t0_r14"
out=$(realpath -m "$1")
saved=$(realpath "$2")
manifest=$(realpath "$3")
export ARCANA_GAMG_MODES=3
prior=$(realpath "$4")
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
mkdir -m 700 "$out/private-input"
"$py" - "$prior" "$out/private-input" <<'PIN'
from pathlib import Path
import hashlib,json,sys
d,o=map(Path,sys.argv[1:])
manifest=(d/"MANIFEST.json").read_bytes()
assert hashlib.sha256(manifest).hexdigest()=="010f688011bc29c6e38e2d1dcc7668dc39aecf02b98c9df9ba8daa127c275086"
member="gamg_three/buildsrc/modes.txt"
data=(d/member).read_bytes()
sha=hashlib.sha256(data).hexdigest()
assert sha==json.loads(manifest)["files"][member]
(o/"modes.txt").write_bytes(data)
(o/"SHA256SUMS").write_text(sha+"  modes.txt\n")
PIN
(cd "$out/private-input" && sha256sum -c SHA256SUMS)
chmod 400 "$out/private-input/modes.txt"
export ARCANA_PRIVATE_MODE_FILE=/arcana-run-input/modes.txt
"$py" "$suite/build_backend.py" "$saved/buildsrc/solver.cc" "$src" "$r14/bounded_chebyshev.hh" "$r15/vector_gamg.hh"
cp "$repo/experiments/r6_t0_r8/g49/CMakeLists.txt" "$src"
sha256sum "$suite/contract.json" "$r14/g49_equivalence_proposed.json" > "$out/contracts.sha256"
s=$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")
container=$(realpath "$s/containers/arcana-aspect-v310")/ROOT
sha256sum -c "$saved/runtime.sha" > "$out/runtime.log"
export PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_btl_vader_single_copy_mechanism=none
unset DISPLAY
p=("$s/bin/proot-x86_64-4_8_0" -r "$container" -b /proc -b /dev -b "$src:/tmp" -b "$saved:/mnt" -b "$out/private-input:/arcana-run-input" -b "$out:/results" -w /tmp)
timeout -k 5 120 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout -k 5 600 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
for stage in probe solve; do
    label="bounded_exact.$stage"
    (
        ulimit -v 2621440
        /usr/bin/time -v timeout -k 5 150 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/mpiexec \
            --bind-to none --nooversubscribe -np 4 /tmp/build/arcana_g49_solver bounded_exact "/results/$label" "$stage"
    ) > "$out/$label.log" 2>&1
done
