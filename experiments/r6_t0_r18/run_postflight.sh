#!/usr/bin/env bash
set -euo pipefail
out=$(realpath "$1")
repo=$(git rev-parse --show-toplevel)
suite="$repo/experiments/r6_t0_r18"
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
runtime=$(realpath "$7")
state=$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")
container=$(realpath "$state/containers/arcana-aspect-v310")/ROOT
export PYTHONDONTWRITEBYTECODE=1 PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
unset DISPLAY
sha256sum -c "$runtime/mpi/runtime.sha" > "$out/audit_runtime.log"
timeout -k 5 120 taskset -c 10 "$py" "$suite/postflight_fgmres.py" "$out" "$2" "$3" "$4" "$5" "$6" prepare
timeout -k 5 150 taskset -c 10 "$state/bin/proot-x86_64-4_8_0" -r "$container" -b /proc -b /dev \
    -b "$runtime/mpi/buildsrc/build:/tmp" -b "$out:/mnt" -w /tmp \
    /tmp/arcana_g49_solver 4 /mnt/audit_input.txt audit > "$out/audit.log" 2>&1
timeout -k 5 120 taskset -c 10 "$py" "$suite/postflight_fgmres.py" "$out" "$2" "$3" "$4" "$5" "$6" finalize
