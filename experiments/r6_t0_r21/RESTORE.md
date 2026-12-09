# Ripristino della campagna R21

Dal checkout R21 con `arcana-r6-linux`, Git LFS e Zstandard.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$PATH"
export PYTHONPATH="$PWD/src" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch evidence/r6-t0-p1r21-20261209-new01 \
  https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r21.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
python experiments/r6_t0_r21/verify.py "$d/unpacked/R6_T0_P1R21_20261209_NEW01"
```

Il ripristino verifica clock ed esiti dei checkpoint, metadati degli output nativi e readback HistoryStore. Per ricalcolare i bilanci PAPA, installare il wheel GSW incluso in una directory privata e usare `papa_budget.py OUT ROOT --native-terms`. Il percorso di output deve essere nuovo. Il calcolo legge i NetCDF convertiti in CDF2 dal tool già disponibile `nccopy`. I NetCDF nativi sono conservati. I binari e i moduli selezionati sono per l'ABI FAIR descritta nei log. La verifica del bundle non lancia i motori. Gli oggetti intermedi di compilazione restano su FAIR.

Le build si riproducono da sorgenti e revisioni fissate usando gli script, il runtime persistente GCC 11.4/OpenMPI 4.1.2/HDF5 OpenMPI e la struttura `private_runtime` documentata nelle build. `netcdf_build.sh` riproduce il primo install. `netcdff_rebuild.sh` seleziona il binding parallelo reale dopo il coupon C. `xios_build.sh` usa gli archivi upstream FCM già estratti e la dipendenza Perl URI in `fcm_perl`. Il supervisore oscura i tag effimeri in fase di confezionamento.
