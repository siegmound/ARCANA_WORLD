#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
B="$(realpath "$1")"
output="$(realpath -m "$2")"
proof="$(realpath "$3")"
python3 - "$proof" <<'PY'
import json,sys
from pathlib import Path
data=json.loads(Path(sys.argv[1]).read_text())
assert [x['mesh'] for x in data]==[62,496] and all(x['passed'] for x in data)
PY
mkdir "$output"
S="$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")"
C="$(realpath "$S/containers/arcana-aspect-v310")/ROOT"
export PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_btl_vader_single_copy_mechanism=none
unset DISPLAY
p=("$S/bin/proot-x86_64-4_8_0" -r "$C" -b /proc -b /dev -b "$B:/tmp" -b "$output:/mnt" -w /tmp)
if [ "$#" -eq 5 ]; then
  sequence=("$4:$5")
else
  sequence=(2:2 4:2 2:4 4:4 2:8 4:8)
fi
for case in "${sequence[@]}"; do
  n="${case%:*}"
  ranks="${case#*:}"
  cores=(4 20 36 52 5 21 37 53)
  affinity="$(IFS=,; echo "${cores[*]:0:ranks}")"
  (
    ulimit -v 1572864
    /usr/bin/time -v timeout -k 5 480 taskset -c "$affinity" "${p[@]}" /usr/bin/mpiexec \
      --bind-to none --nooversubscribe -np "$ranks" /tmp/build/arcana_g49_solver "$n" "/mnt/native_${n}_${ranks}.txt"
  ) > "$output/native_${n}_${ranks}.log" 2>&1
  test -s "$output/native_${n}_${ranks}.txt"
done
