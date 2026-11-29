#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
out="$(realpath -m "$1")"
retained="$(realpath "$2")"
s5="$(realpath "$3")"
atlas="$(realpath "$4")"
variant="${5:-regular}"
mkdir "$out" "$out/buildsrc"
B="$out/buildsrc"
cp "$retained"/{solver.cc,kernel_base.hh,CMakeLists.txt} "$B"
export PYTHONDONTWRITEBYTECODE=1 PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_btl_vader_single_copy_mechanism=none
unset DISPLAY
PY=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
taskset -c 11 "$PY" "$repo/experiments/r6_t0_r12/pc_matrix.py" "$out/block.petsc" "$s5" "$variant" > "$out/block.log" 2>&1
python3 - "$repo" "$B" "$variant" <<'PY'
from pathlib import Path
import sys
repo,B=map(Path,sys.argv[1:3])
p=B/"solver.cc"
s=p.read_text()
anchor="static int distributed("
assert s.count(anchor)==1
config=(repo/"experiments/r6_t0_r12/pc_distributed.hh").read_text()
if sys.argv[3]=="coarse":
    config="#define ARCANA_SEPARATE_COARSE\n"+config
s=s.replace(anchor,config+"\n"+anchor)
start=s.index("  if(blocks) P=block_preconditioner(A")
end=s.index("  ck(KSPSolve(ksp,b,x));",start)
s=s[:start]+"  P=associated_pc(A,ksp,pc,l,first,last,comm);\n"+s[end:]
s=s.replace("if(reason<=0 && !blocks) throw std::runtime_error(\"MPI factorization\");","// Preserve the negative iterative verdict for postflight.")
p.write_text(s)
PY
S="$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")"
C="$(realpath "$S/containers/arcana-aspect-v310")/ROOT"
sha256sum "$C/home/dealii/aspect/bin/aspect-release" > "$out/runtime.sha"
grep -q '^4068070e47ac1a10b17ebd476d5286d7f22bdf1060f12d8c388b99cf69b263cb ' "$out/runtime.sha"
p=("$S/bin/proot-x86_64-4_8_0" -r "$C" -b /proc -b /dev -b "$B:/tmp" -b "$out:/mnt" -b "$atlas:/atlas" -w /tmp)
timeout 120 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout 600 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
(
  ulimit -v 1572864
  /usr/bin/time -v timeout -k 5 180 taskset -c 4-5,20-21,36-37,52-53 "${p[@]}" /usr/bin/mpiexec     --bind-to none --nooversubscribe -np 8 /tmp/build/arcana_g49_solver 4 /mnt/state
) > "$out/solve.log" 2>&1
test -s "$out/state"
