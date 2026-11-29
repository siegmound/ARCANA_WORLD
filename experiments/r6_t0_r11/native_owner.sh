#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
out="$(realpath -m "$1")"
atlas="$(realpath "$2")"
test "$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["no_root_topology_bootstrap"])' "$atlas/report.json")" = True
mkdir "$out" "$out/buildsrc"
B="$out/buildsrc"
cp "$repo/experiments/r6_t0_r8/g49/CMakeLists.txt" "$B"
cp "$repo/experiments/r6_t0_r7/g49/kernel.cc" "$B/kernel_base.hh"
python3 "$repo/experiments/r6_t0_r10/g49/generate.py" "$B/solver.cc"
python3 - "$repo" "$B" <<'PY'
from pathlib import Path
import sys
repo,B=map(Path,sys.argv[1:])
p=B/"solver.cc"
s=p.read_text()
assert s.count("  if(rank==0) initial_topology(n,cells,l);\n  shard(comm,cells,l);")==1
s=s.replace("static int distributed",(repo/"experiments/r6_t0_r11/native_atlas.hh").read_text()+"\nstatic int distributed")
s=s.replace("  if(rank==0) initial_topology(n,cells,l);\n  shard(comm,cells,l);","  import_rank_atlas(comm,cells,l);")
s=s.replace("  export_operator(A,b,output,comm);","""  export_operator(A,b,output,comm);
  ck(VecDestroy(&residual));ck(VecDestroy(&y));ck(VecDestroy(&v));
  ck(VecDestroy(&b));ck(VecDestroy(&x));ck(MatDestroy(&A));
  return 0;""")
p.write_text(s)
PY
S="$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")"
C="$(realpath "$S/containers/arcana-aspect-v310")/ROOT"
sha256sum "$C/home/dealii/aspect/bin/aspect-release" > "$out/runtime.sha"
grep -q '^4068070e47ac1a10b17ebd476d5286d7f22bdf1060f12d8c388b99cf69b263cb ' "$out/runtime.sha"
export PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_btl_vader_single_copy_mechanism=none
unset DISPLAY
p=("$S/bin/proot-x86_64-4_8_0" -r "$C" -b /proc -b /dev -b "$B:/tmp" -b "$out:/mnt" -b "$atlas:/atlas" -w /tmp)
timeout 120 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout 600 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
(ulimit -v 1572864
/usr/bin/time -v timeout -k 5 180 taskset -c 4-5,20-21,36-37,52-53 "${p[@]}" /usr/bin/mpiexec --bind-to none --nooversubscribe -np 8 /tmp/build/arcana_g49_solver 4 /mnt/rootfree) > "$out/assembly.log" 2>&1
test -s "$out/rootfree.petsc"
