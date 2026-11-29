#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
out="$(realpath -m "$1")"
mkdir "$out"
cp "$repo"/experiments/r6_t0_r8/g49/{CMakeLists.txt,solver.cc} "$out"
cp "$repo"/experiments/r6_t0_r7/g49/kernel.cc "$out/kernel_base.hh"
S="$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")"
C="$(realpath "$S/containers/arcana-aspect-v310")/ROOT"
git -C "$C/home/dealii/aspect" rev-parse HEAD > "$out/abi.log"
sha256sum "$C/home/dealii/aspect/bin/aspect-release" >> "$out/abi.log"
test "$(head -1 "$out/abi.log")" = 30eb77ee5da186137d436dbad35c6cb3cab64b69
grep -q '^4068070e47ac1a10b17ebd476d5286d7f22bdf1060f12d8c388b99cf69b263cb ' "$out/abi.log"
export PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self
unset DISPLAY
p=("$S/bin/proot-x86_64-4_8_0" -r "$C" -b /proc -b /dev -b "$out:/tmp" -w /tmp)
timeout 120 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout 600 "${p[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
if [ "${2:-}" = build-only ]; then exit 0; fi
for n in 2 4; do
  (
    ulimit -v 12582912
    /usr/bin/time -v timeout -k 5 480 "${p[@]}" /tmp/build/arcana_g49_solver "$n" "/tmp/native_$n.txt"
  ) > "$out/run_$n.log" 2>&1
  test -s "$out/native_$n.txt.audit"
done
