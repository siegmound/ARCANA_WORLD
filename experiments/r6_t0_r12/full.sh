#!/usr/bin/env bash
set -euo pipefail
repo="$(git rev-parse --show-toplevel)"
out="$(realpath -m "$1")"
old="$(realpath "$2")"
base=experiments/r6_t0_r12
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
d=repo/"experiments/r6_t0_r12"
s=s.replace("static int distributed",(d/"import_rank.hh").read_text()+"\nstatic int distributed")
s=s.replace("  if(rank==0) initial_topology(n,cells,l);\n  shard(comm,cells,l);","  import_rank_atlas(comm,n,cells,l);")
s=s.replace("static_cast<PetscInt>(496)*rank/ranks","static_cast<PetscInt>(n==2?62:496)*rank/ranks")
s=s.replace("int main(int argc,char **argv)",(d/"atlas.hh").read_text()+"\nint main(int argc,char **argv)",1)
s=s.replace("  if(argc!=3 && argc!=4)","  if(argc==4 && std::string(argv[1])==\"export\") {export_atlas(argv[3],std::stoul(argv[2])); return 0;}\n  if(argc!=3 && argc!=4)",1)
p.write_text(s)
PY
S="$(realpath "$repo/../ARCANA_ASPECT_TOOLS/udocker-state")"
C="$(realpath "$S/containers/arcana-aspect-v310")/ROOT"
sha256sum "$C/home/dealii/aspect/bin/aspect-release" > "$out/runtime.sha"
grep -q '^4068070e47ac1a10b17ebd476d5286d7f22bdf1060f12d8c388b99cf69b263cb ' "$out/runtime.sha"
export PROOT_NO_SECCOMP=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export OMPI_MCA_pml=ob1 OMPI_MCA_btl=self,vader OMPI_MCA_btl_vader_single_copy_mechanism=none
unset DISPLAY
p=("$S/bin/proot-x86_64-4_8_0" -r "$C" -b /proc -b /dev -b "$B:/tmp" -b "$out:/mnt" -w /tmp)
timeout 120 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake -S /tmp -B /tmp/build -DAspect_DIR=/home/dealii/aspect/build > "$out/configure.log" 2>&1
timeout 600 taskset -c 4,20,36,52 "${p[@]}" /usr/bin/cmake --build /tmp/build --parallel 4 > "$out/build.log" 2>&1
timeout 120 taskset -c 4 "${p[@]}" /tmp/build/arcana_g49_solver export 2 /mnt/small_reference_atlas.txt > "$out/export.log" 2>&1
M=/tmp/arcana-r5-mpi-venv
test -x "$M/bin/mpiexec"
cores=(4 20 36 52 5 21 37 53)
for n in 2 4; do
  for r in 1 2 4 8; do
    affinity="$(IFS=,; echo "${cores[*]:0:r}")"
    atlas="$old/atlas_$r"
    if [ "$n" = 2 ]; then
      atlas="$out/small_atlas_$r"
      mkdir "$atlas"
      LD_LIBRARY_PATH="$M/lib:${LD_LIBRARY_PATH:-}" PATH="$M/bin:$PATH" timeout 120 taskset -c "$affinity"         "$M/bin/mpiexec" -launcher fork -n "$r" "$M/bin/python" "$base/mpi_atlas.py" "$atlas" "$out/small_reference_atlas.txt" 2 > "$out/small_atlas_$r.log" 2>&1
    fi
    test -s "$atlas/report.json"
    (
      ulimit -v 1572864
      /usr/bin/time -v timeout -k 5 250 taskset -c "$affinity" "${p[@]}" -b "$atlas:/atlas" /usr/bin/mpiexec         --bind-to none --nooversubscribe -np "$r" /tmp/build/arcana_g49_solver "$n" "/mnt/state_${n}_$r"
    ) > "$out/mpi_${n}_$r.log" 2>&1
    test -s "$out/state_${n}_$r"
    timeout 150 taskset -c 4 "${p[@]}" /tmp/build/arcana_g49_solver "$n" "/mnt/state_${n}_$r" audit > "$out/audit_${n}_$r.log" 2>&1
  done
done
