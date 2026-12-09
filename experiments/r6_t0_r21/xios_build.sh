#!/bin/bash
set -euo pipefail
export LD_LIBRARY_PATH=/mnt/nc_install/lib
export PERL5LIB=/mnt/fcm_perl
cd /mnt/xios2
test "$(git rev-parse HEAD)" = 1ccca372030752a0be38a09e9358085e9473b867
test -f Licence_CeCILL_V2-en.txt
sha256sum Licence_CeCILL_V2-en.txt
sed -e 's@\$HOME/hdf5/hdf5/include@/usr/include/hdf5/openmpi@' \
    -e 's@\$HOME/hdf5/hdf5/lib@/usr/lib/x86_64-linux-gnu/hdf5/openmpi@' \
    -e 's@\$HOME/netcdf4/@/mnt/nc_install/@' arch/arch-GCC_LINUX.env > arch/arch-ARCANA_FAIR.env
cp arch/arch-GCC_LINUX.path arch/arch-ARCANA_FAIR.path
sed 's/-O3 -DBOOST_DISABLE_ASSERTS/-O1 -DBOOST_DISABLE_ASSERTS/; s/-O3$/-O1/' \
  arch/arch-GCC_LINUX.fcm > arch/arch-ARCANA_FAIR.fcm
sha256sum arch/arch-ARCANA_FAIR.*
./make_xios --prod --arch ARCANA_FAIR --netcdf_lib netcdf4_par --job 8
test -s lib/libxios.a
test -s bin/xios_server.exe
find inc -iname '*xios*.mod' -exec sha256sum {} \;
sha256sum lib/libxios.a bin/xios_server.exe
ldd bin/xios_server.exe
