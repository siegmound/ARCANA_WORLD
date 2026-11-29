#!/usr/bin/env bash
set -euo pipefail
out=$(realpath -m "$1")
wip=$(realpath "$2")
r11=$(realpath "$3")
r12=$(realpath "$4")
oracle=$(realpath "$5")
repo=$(git rev-parse --show-toplevel)
suite="$repo/experiments/r6_t0_r13"
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
export PYTHONDONTWRITEBYTECODE=1 PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
unset DISPLAY
s=$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")
container=$(realpath "$s/containers/arcana-aspect-v310")/ROOT
sha256sum -c "$r12/mpi/runtime.sha"
timeout -k 5 120 taskset -c 10 "$py" "$suite/postflight.py" "$out" "$wip/pc_retry" "$r11" "$r12" "$oracle" prepare
for case in exact pressure rational; do
    timeout -k 5 150 taskset -c 10 "$s/bin/proot-x86_64-4_8_0" -r "$container" -b /proc -b /dev \
        -b "$r12/mpi/buildsrc/build:/tmp" -b "$out:/mnt" -w /tmp \
        /tmp/arcana_g49_solver 4 "/mnt/$case.txt" audit > "$out/$case.audit.log" 2>&1
done
timeout -k 5 120 taskset -c 10 "$py" "$suite/postflight.py" "$out" "$wip/pc_retry" "$r11" "$r12" "$oracle" finalize
