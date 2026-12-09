#!/bin/bash
set -euo pipefail
export LD_LIBRARY_PATH=/mnt/ncf_install/lib:/mnt/nc_install/lib
unset DISPLAY
nemo=/mnt/nemo/cfgs/PAPA_R21
ref=/mnt/nemo/cfgs/C1D_PAPA/EXPREF
test -x "$nemo/EXP00/nemo"
test -x /mnt/xios2/bin/xios_server.exe
cp -L "$ref"/namelist_{cfg,ref} "$ref"/*.xml /tmp
cp /mnt/papa_input/*.nc /tmp
sed -i -E 's/^([[:space:]]*nn_itend[[:space:]]*=).*/\1 240/; s/^([[:space:]]*nn_stock[[:space:]]*=).*/\1 240/' /tmp/namelist_cfg
# Output-only variant. Keep the upstream daily groups and add per-step native diagnostics.
cat > /tmp/diag_fields.xml <<'XML'
      <file_group id="1ts" output_freq="1ts" output_level="10" enabled=".TRUE.">
        <file id="r21_col_t" name_suffix="_R21" description="R21 balances">
          <field field_ref="toce" name="theta_native" operation="instant"/>
          <field field_ref="soce" name="SP_native" operation="instant"/>
          <field field_ref="e3t" name="thickness" operation="instant"/>
          <field field_ref="ssh" name="ssh_native" operation="instant"/>
          <field field_ref="empmr" name="freshwater_out" operation="instant"/>
          <field field_ref="qns_oce" name="heat_non_solar_in" operation="instant"/>
          <field field_ref="qsr_oce" name="heat_solar_in" operation="instant"/>
          <field field_ref="saltflx" name="surface_salt_flux" operation="instant"/>
          <field field_ref="emp_x_sst" name="water_x_theta" operation="instant"/>
          <field field_ref="emp_x_sss" name="water_x_SP" operation="instant"/>
        </file>
      </file_group>
XML
awk '/<file_group id="1ts"/ {while (getline row < "/tmp/diag_fields.xml") print row; next} {print}' \
   /tmp/file_def_nemo-oce.xml > /tmp/file_def_new.xml
mv /tmp/file_def_new.xml /tmp/file_def_nemo-oce.xml
sha256sum /tmp/namelist_{cfg,ref} /tmp/*.xml /tmp/*.nc "$nemo/EXP00/nemo" /mnt/xios2/bin/xios_server.exe
cd /tmp
mpirun --bind-to none --mca pml ob1 --mca btl self,vader --mca btl_vader_single_copy_mechanism none \
   -np 1 "$nemo/EXP00/nemo" : -np 1 /mnt/xios2/bin/xios_server.exe
test -f ocean.output
test "$(tr -d '[:space:]' < time.step)" = 240
test -s C1D_PAPA_00000240_restart.nc
grep -E 'nn_itend|C1D_PAPA_00000240_restart.nc.*close|close file:.*00000240' ocean.output | tail -15
