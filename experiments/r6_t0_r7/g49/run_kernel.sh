#!/usr/bin/env bash
set -euo pipefail

# FAIR-only build against the retained dependency stack. No installation.
repo="$(git rev-parse --show-toplevel)"
dest="$(realpath -m "$1")"
parent="$(realpath "$2")"
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
src="$repo/experiments/r6_t0_r7"
stack="$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")"
root="$(realpath "$stack/containers/arcana-aspect-v310")/ROOT"
upstream="$root/home/dealii/aspect"
expected=4068070e47ac1a10b17ebd476d5286d7f22bdf1060f12d8c388b99cf69b263cb
export PROOT_NO_SECCOMP=1 PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self
unset DISPLAY

test "$(git -C "$upstream" rev-parse HEAD)" = 30eb77ee5da186137d436dbad35c6cb3cab64b69
printf '%s  %s\n' "$expected" "$upstream/bin/aspect-release" | sha256sum -c
mkdir "$dest"
cp "$src/g49/kernel.cc" "$src/g49/CMakeLists.txt" "$dest/"
p=("$stack/bin/proot-x86_64-4_8_0" -r "$root" -b /proc -b /dev -b "$dest:/tmp" -w /tmp)
taskset -c 4-5,20-21,36-37,52-53 timeout 120 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build \
  -DAspect_DIR=/home/dealii/aspect/build > "$dest/configure.log" 2>&1
taskset -c 4-5,20-21,36-37,52-53 timeout 600 "${p[@]}" /usr/bin/cmake --build /tmp/build \
  --parallel 4 > "$dest/build.log" 2>&1
for base in 2 4; do
  oracle="$parent/oracle"
  if [ "$base" = 4 ]; then oracle="$parent/oracle_full"; fi
  "$py" "$src/g49_exchange.py" prepare "$base" "$oracle" "$dest/mesh_${base}.txt"
  /usr/bin/time -v taskset -c 4 timeout -k 5 300 "${p[@]}" /tmp/build/arcana_g49_kernel \
    "/tmp/mesh_${base}.txt" "/tmp/result_${base}.txt" > "$dest/run_${base}.log" 2>&1
  "$py" "$src/g49_exchange.py" compare "$base" "$oracle" "$dest/result_${base}.txt" "$dest/verdict_${base}.json"
done
printf '%s  %s\n' "$expected" "$upstream/bin/aspect-release" | sha256sum -c
