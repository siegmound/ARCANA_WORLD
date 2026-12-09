#!/bin/bash
set -euo pipefail
export CC=mpicc FC=mpif90 LD_LIBRARY_PATH=/mnt/nc_install/lib
test "$(/mnt/nc_install/bin/nc-config --has-parallel4)" = yes
cmake -S /mnt/netcdf-fortran -B /mnt/ncf_build_parallel -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_INSTALL_PREFIX=/mnt/ncf_install -DCMAKE_PREFIX_PATH=/mnt/nc_install \
  -DHAVE_PARALLEL=ON -DENABLE_TESTS=OFF
cmake --build /mnt/ncf_build_parallel --parallel 4
cmake --install /mnt/ncf_build_parallel
nm -D /mnt/ncf_install/lib/libnetcdff.so | grep 'U nc_create_par_fortran'
export LD_LIBRARY_PATH=/mnt/ncf_install/lib:/mnt/nc_install/lib
mpif90 -I/mnt/ncf_install/include /opt/netcdf_coupon.f90 -L/mnt/ncf_install/lib -L/mnt/nc_install/lib -lnetcdff -lnetcdf -o /tmp/coupon_F
unset DISPLAY
mpirun -np 2 --bind-to none --mca pml ob1 --mca btl self,vader \
    --mca btl_vader_single_copy_mechanism none /tmp/coupon_F
/mnt/nc_install/bin/ncdump -v v /tmp/r21-parallel.nc
sha256sum /mnt/ncf_install/lib/libnetcdff.so /mnt/ncf_install/include/netcdf.mod
