#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
out="$(realpath -m "$1")"
a="$(realpath "$2")"
s5="$(realpath "$3")"
mkdir "$out" "$out/buildsrc"
B="$out/buildsrc"
cp "$repo/experiments/r6_t0_r13/distributed_pc.cc" "$B/solver.cc"
cp "$repo/experiments/r6_t0_r8/g49/CMakeLists.txt" "$B"
cp "$a" "$out/frozen.petsc"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
taskset -c 4 "$PY" "$repo/experiments/r6_t0_r13/build_pc.py" "$out/blocks" "$s5" > "$out/blocks.log" 2>&1
S="$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")"
C="$(realpath "$S/containers/arcana-aspect-v310")/ROOT"
sha256sum "$C/home/dealii/aspect/bin/aspect-release" > "$out/runtime.sha"
grep -q '^4068070e47ac1a10b17ebd476d5286d7f22bdf1060f12d8c388b99cf69b263cb ' "$out/runtime.sha"
export PROOT_NO_SECCOMP=1 OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_btl_vader_single_copy_mechanism=none
unset DISPLAY
p=("$S/bin/proot-x86_64-4_8_0" -r "$C" -b /proc -b /dev -b "$B:/tmp" -b "$out:/mnt" -w /tmp)
timeout 120 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout 600 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
shift 3
if [ "$#" = 0 ]; then set -- exact amg pressure rational; fi
for case in "$@"; do
  (
    ulimit -v 2621440
    /usr/bin/time -v timeout -k 5 150 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/mpiexec       --bind-to none --nooversubscribe -np 4 /tmp/build/arcana_g49_solver "$case" "/mnt/$case"
  ) > "$out/$case.log" 2>&1 || printf '%s\n' "$case failed $?" >> "$out/failures.txt"
done
