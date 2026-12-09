#!/bin/bash
set -euo pipefail
unset DISPLAY
export LD_LIBRARY_PATH=/mnt/nc_install/lib
test "$(/mnt/nc_install/bin/nc-config --has-parallel4)" = yes
mpicc -I/mnt/nc_install/include /opt/netcdf_coupon.c -L/mnt/nc_install/lib -lnetcdf -o /tmp/coupon_C
mpif90 -I/mnt/nc_install/include /opt/netcdf_coupon.f90 -L/mnt/nc_install/lib -lnetcdff -lnetcdf -o /tmp/coupon_F
ldd /tmp/coupon_F
mp=(mpirun -np 2 --bind-to none --mca pml ob1 --mca btl self,vader --mca btl_vader_single_copy_mechanism none)
"${mp[@]}" /tmp/coupon_C
/mnt/nc_install/bin/ncdump -v v /tmp/r21-parallel-C.nc
"${mp[@]}" /tmp/coupon_F
/mnt/nc_install/bin/ncdump -v v /tmp/r21-parallel.nc
sha256sum /mnt/nc_install/lib/libnetcdf.so /mnt/nc_install/lib/libnetcdff.so /mnt/nc_install/include/netcdf.mod
