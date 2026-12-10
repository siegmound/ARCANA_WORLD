#!/bin/bash
set -euo pipefail
export LD_LIBRARY_PATH=/mnt/ncf_install/lib:/mnt/nc_install/lib
unset DISPLAY
nemo=/mnt/nemo/cfgs/PAPA_R21/EXP00/nemo
server=/mnt/xios2/bin/xios_server.exe
cp /data/namelist_{cfg,ref} /data/*.xml /data/init_PAPASTATION_m06d15.nc /data/chlorophyll_PAPASTATION.nc /data/forcing_C1D_PAPA_y2010.nc /data/forcing_C1D_PAPA_y2011.nc /tmp
sed -i '/^&namtrd/,+2 { /^\//i\   ln_glo_trd = .true.\n   nn_trd = 1
}' /tmp/namelist_cfg
if ! grep -Eq '^ *ln_glo_trd *= *\.true\.' /tmp/namelist_cfg; then
    printf '\n&namtrd\n   ln_glo_trd = .true.\n   nn_trd = 1\n/\n' >> /tmp/namelist_cfg
fi
cd /tmp
mpirun --bind-to none --mca pml ob1 --mca btl self,vader --mca btl_vader_single_copy_mechanism none \
   -np 1 "$nemo" : -np 1 "$server"
test "$(tr -d '[:space:]' < time.step)" = 240
cmp /data/C1D_PAPA_00000240_restart.nc /tmp/C1D_PAPA_00000240_restart.nc
