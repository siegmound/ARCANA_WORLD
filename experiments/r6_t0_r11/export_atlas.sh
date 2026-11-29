#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
out="$(realpath -m "$1")"
mkdir "$out" "$out/buildsrc"
B="$out/buildsrc"
cp "$repo/experiments/r6_t0_r8/g49/CMakeLists.txt" "$B"
cp "$repo/experiments/r6_t0_r7/g49/kernel.cc" "$B/kernel_base.hh"
cp "$repo/experiments/r6_t0_r11/export.hh" "$B/atlas.hh"
python3 - "$repo" "$B" <<'PY'
from pathlib import Path
import sys
repo, B = map(Path,sys.argv[1:])
old=(repo/"experiments/r6_t0_r8/g49/solver.cc").read_text()
old=old.replace("int main(int argc,char **argv)","#include \"atlas.hh\"\nint main(int argc,char **argv)",1)
old=old.replace("  if(argc!=3 && argc!=4)","  if(argc==2) { export_atlas(argv[1]); return 0; }\n  if(argc!=3 && argc!=4)",1)
(B/"solver.cc").write_text(old)
PY
S="$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")"
C="$(realpath "$S/containers/arcana-aspect-v310")/ROOT"
sha256sum "$C/home/dealii/aspect/bin/aspect-release" > "$out/runtime.sha"
grep -q '^4068070e47ac1a10b17ebd476d5286d7f22bdf1060f12d8c388b99cf69b263cb ' "$out/runtime.sha"
export PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
unset DISPLAY
p=("$S/bin/proot-x86_64-4_8_0" -r "$C" -b /proc -b /dev -b "$B:/tmp" -b "$out:/mnt" -w /tmp)
timeout 120 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout 600 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
timeout 120 taskset -c 4 "${p[@]}" /tmp/build/arcana_g49_solver /mnt/atlas.txt > "$out/export.log" 2>&1
test -s "$out/atlas.txt"
