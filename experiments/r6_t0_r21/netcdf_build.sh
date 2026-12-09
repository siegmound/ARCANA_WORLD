#!/bin/bash
set -euo pipefail
export CC=mpicc FC=mpif90
export PATH=/usr/bin:/bin
hdf=/usr/lib/x86_64-linux-gnu/hdf5/openmpi
cmake -S /mnt/netcdf-c -B /mnt/nc_build_c -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/mnt/nc_install -DHDF5_PREFER_PARALLEL=ON -DHDF5_ROOT="$hdf" \
  -DENABLE_NETCDF_4=ON -DENABLE_DAP=OFF -DENABLE_BYTERANGE=OFF -DENABLE_NCZARR=OFF \
  -DENABLE_TESTS=OFF -DBUILD_TESTING=OFF
cmake --build /mnt/nc_build_c --parallel 4
cmake --install /mnt/nc_build_c
test "$(/mnt/nc_install/bin/nc-config --has-parallel4)" = yes
export LD_LIBRARY_PATH=/mnt/nc_install/lib
cmake -S /mnt/netcdf-fortran -B /mnt/nc_build_f -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/mnt/nc_install -DCMAKE_PREFIX_PATH=/mnt/nc_install -DENABLE_TESTS=OFF
cmake --build /mnt/nc_build_f --parallel 4
cmake --install /mnt/nc_build_f
/mnt/nc_install/bin/nc-config --all
/mnt/nc_install/bin/nf-config --all
ldd /mnt/nc_install/lib/libnetcdf.so
ldd /mnt/nc_install/lib/libnetcdff.so
