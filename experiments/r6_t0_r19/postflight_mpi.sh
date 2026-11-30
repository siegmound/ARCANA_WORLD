#!/usr/bin/env bash
set -euo pipefail
out=$(realpath "$1")
repo=$(git rev-parse --show-toplevel)
suite="$repo/experiments/r6_t0_r19"
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
runtime=$(realpath "$7")
state=$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")
container=$(realpath "$state/containers/arcana-aspect-v310")/ROOT
export PYTHONDONTWRITEBYTECODE=1 PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
unset DISPLAY
sha256sum -c "$runtime/mpi/runtime.sha" > "$out/audit_runtime.log"
for folder in "$out"/[0-9]*_[1248]; do
    if [[ ! -s "$folder/fgmres.state" ]]; then continue; fi
    cell_rank=$(basename "$folder")
    base=4
    if [[ "$cell_rank" == 62_* ]]; then base=2; fi
    args=("$folder" "$2" "$3" "$4" "$5" "$6" "$base" "${cell_rank##*_}")
    timeout -k 5 120 taskset -c 10 "$py" "$suite/postflight_mpi.py" "${args[@]}" prepare
    timeout -k 5 150 taskset -c 10 "$state/bin/proot-x86_64-4_8_0" -r "$container" -b /proc -b /dev \
      -b "$runtime/mpi/buildsrc/build:/tmp" -b "$folder:/mnt" -w /tmp \
      /tmp/arcana_g49_solver "$base" /mnt/audit_input.txt audit > "$folder/audit.log" 2>&1
    timeout -k 5 120 taskset -c 10 "$py" "$suite/postflight_mpi.py" "${args[@]}" finalize
done
