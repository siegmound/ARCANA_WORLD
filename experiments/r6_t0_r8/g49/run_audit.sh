#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
build="$(realpath "$1")"
input="$(realpath "$2")"
dest="$(realpath -m "$3")"
mkdir "$dest"
S="$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")"
C="$(realpath "$S/containers/arcana-aspect-v310")/ROOT"
export PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset DISPLAY
p=("$S/bin/proot-x86_64-4_8_0" -r "$C" -b /proc -b /dev -b "$build:/tmp" -b "$dest:/mnt" -w /tmp)
for n in 2 4; do
 for ranks in 2 4 8; do
  f="native_${n}_${ranks}.txt"
  parent="mpi_${n}_${ranks}"
  if [ "$n:$ranks" = 2:2 ]; then parent=mpi01; fi
  if [ -f "$input/$f" ]; then cp "$input/$f" "$dest/"
  else cp "$input/$parent/$f" "$dest/"; fi
  timeout 90 taskset -c 6 "${p[@]}" /tmp/build/arcana_g49_solver "$n" "/mnt/$f" audit > "$dest/$f.log" 2>&1
  test -s "$dest/$f.audit"
 done
done
