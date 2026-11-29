#!/usr/bin/env bash
set -euo pipefail
repo=$(git rev-parse --show-toplevel)
out=$(realpath -m "$1")
saved=$(realpath "$2")
mkdir "$out" "$out/buildsrc"
src="$out/buildsrc"
cp "$saved/buildsrc/solver.cc" "$src/distributed_pc.cc"
cp "$repo/experiments/r6_t0_r13/amg_probe.cc" "$src/solver.cc"
cp "$repo/experiments/r6_t0_r8/g49/CMakeLists.txt" "$src"
s=$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")
container=$(realpath "$s/containers/arcana-aspect-v310")/ROOT
sha256sum -c "$saved/runtime.sha"
export PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_btl_vader_single_copy_mechanism=none
unset DISPLAY
p=("$s/bin/proot-x86_64-4_8_0" -r "$container" -b /proc -b /dev -b "$src:/tmp" -b "$saved:/mnt" -w /tmp)
timeout -k 5 120 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout -k 5 600 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
(
    ulimit -v 2621440
    /usr/bin/time -v timeout -k 5 150 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/mpiexec \
       --bind-to none --nooversubscribe -np 4 /tmp/build/arcana_g49_solver
) > "$out/action.log" 2>&1
