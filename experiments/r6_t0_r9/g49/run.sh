#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
output="$(realpath -m "$1")"
mkdir "$output" "$output/buildsrc"
B="$output/buildsrc"
cp "$repo/experiments/r6_t0_r8/g49/CMakeLists.txt" "$B"
cp "$repo/experiments/r6_t0_r7/g49/kernel.cc" "$B/kernel_base.hh"
python3 "$repo/experiments/r6_t0_r9/g49/instrument.py" "$repo/experiments/r6_t0_r8/g49/solver.cc" "$B/solver.cc" "$repo/experiments/r6_t0_r9/g49/diagnostics.hh" "${2:-regular}"
S="$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")"
C="$(realpath "$S/containers/arcana-aspect-v310")/ROOT"
sha256sum "$C/home/dealii/aspect/bin/aspect-release" > "$output/runtime.sha"
grep -q '^4068070e47ac1a10b17ebd476d5286d7f22bdf1060f12d8c388b99cf69b263cb ' "$output/runtime.sha"
export PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_btl_vader_single_copy_mechanism=none
unset DISPLAY
p=("$S/bin/proot-x86_64-4_8_0" -r "$C" -b /proc -b /dev -b "$B:/tmp" -b "$output:/mnt" -w /tmp)
timeout 120 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$output/configure.log" 2>&1
timeout 600 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$output/build.log" 2>&1
ranks=(1 2 4 8)
if [ "${2:-}" = wide ]; then ranks=(8); fi
for r in "${ranks[@]}"; do
  cores=(4 20 36 52 5 21 37 53)
  affinity="$(IFS=,; echo "${cores[*]:0:r}")"
  (
    ulimit -v 1572864
    /usr/bin/time -v timeout -k 5 420 taskset -c "$affinity" "${p[@]}" /usr/bin/mpiexec \
       --bind-to none --nooversubscribe -np "$r" /tmp/build/arcana_g49_solver 4 "/mnt/rank_${r}.txt"
  ) > "$output/rank_${r}.log" 2>&1
  test -s "$output/rank_${r}.txt.petsc"
  test -s "$output/rank_${r}.txt"
done
