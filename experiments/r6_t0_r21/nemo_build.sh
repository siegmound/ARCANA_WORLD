#!/bin/bash
set -euo pipefail
export PERL5LIB=/mnt/fcm_perl
export LD_LIBRARY_PATH=/mnt/ncf_install/lib:/mnt/nc_install/lib
test -s /mnt/xios2/lib/libxios.a
test -s /mnt/ncf_install/include/netcdf.mod
mpif90 -I/mnt/xios2/inc /opt/xios_abi.f90 -L/mnt/xios2/lib -lxios \
    -L/mnt/nc_install/lib -lnetcdf -lstdc++ -o /tmp/xios_abi
/tmp/xios_abi
sha256sum /tmp/xios_abi /mnt/xios2/lib/libxios.a /mnt/xios2/bin/xios_server.exe
cd /mnt/nemo
test "$(git rev-parse HEAD)" = 5cf0c3d61b751a102fe9de9c8ffe61a7216946cc
cat > arch/arch-arcana_r21.fcm <<'ARCH'
%NCDF_INC -I/mnt/ncf_install/include -I/mnt/nc_install/include
%NCDF_LIB -L/mnt/ncf_install/lib -lnetcdff -L/mnt/nc_install/lib -lnetcdf
%XIOS_INC -I/mnt/xios2/inc
%XIOS_LIB -L/mnt/xios2/lib -lxios -lstdc++
%CPP cpp -Dkey_nosignedzero
%FC mpif90 -c -cpp
%FCFLAGS -O1 -fdefault-real-8 -fdefault-double-8 -fcray-pointer -ffree-line-length-none -fallow-argument-mismatch
%FFLAGS %FCFLAGS
%LD mpif90
%LDFLAGS
%FPPFLAGS -P -C -traditional
%AR ar
%ARFLAGS rs
%MK make
%USER_INC %XIOS_INC %NCDF_INC
%USER_LIB %XIOS_LIB %NCDF_LIB
%CC cc
%CFLAGS -O1
ARCH
sha256sum arch/arch-arcana_r21.fcm
./makenemo -r C1D_PAPA -n PAPA_R21 -m arcana_r21 -j 8
test -s cfgs/PAPA_R21/EXP00/nemo
sha256sum cfgs/PAPA_R21/EXP00/nemo
ldd cfgs/PAPA_R21/EXP00/nemo
