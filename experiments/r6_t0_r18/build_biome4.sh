#!/usr/bin/env bash
# Build the pinned source with a separately restored netCDF/HDF5 sysroot.
set -euo pipefail
src=$(realpath "$1")
deps=$(realpath "$2")
out=$(realpath -m "$3")
test "$(git -C "$src" rev-parse HEAD)" = 4ad9dff37eed339fce88c0fa5802757f86a3ef44
(cd "$src" && sha256sum -c <<'DIGESTS'
23b5194b7b2ca25439f9a97e4f55c147c78ee9198c5f953ca2fac8c4ce689968  biome4.f
962dc05e5621f3fe3b31bbf2fe4fb82686e81613a98c766f24fd2683e0b7dece  biome4driver.f90
DIGESTS
)
mkdir "$out"
cd "$out"
export LD_LIBRARY_PATH="$deps/lib/x86_64-linux-gnu"
timeout 60 /usr/bin/gfortran -g -O2 -ftree-vectorize -march=native -fno-math-errno -fPIC -fopenmp -ffree-line-length-none \
  -I"$deps/include" "$src/parametersmod.f90" "$src/utilitymod.f90" "$src/netcdfmod.f90" \
  "$src/coordsmod.f90" "$src/biome4.f" "$src/biome4driver.f90" -o biome4 \
  -L"$LD_LIBRARY_PATH" "-Wl,-rpath-link,$LD_LIBRARY_PATH" -lnetcdff -lnetcdf
sha256sum biome4
ldd biome4 > linkage.txt
if rg 'not found' linkage.txt; then exit 1; fi
