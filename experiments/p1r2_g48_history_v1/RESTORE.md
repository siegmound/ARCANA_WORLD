# Restore the three FAIR evidence roots

From the development checkout, use unused destination names. On FAIR, the
existing private git-lfs binary can be used without a system installation.

```bash
export PATH=/home/jlpfritas/HPC-POMDP/Arcana/ARCANA_DELIVERY_TOOLS/git-lfs-3.8.1:$PATH
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --branch evidence/p1r2-g48-history-20261129-new01 git@github.com:siegmound/ARCANA_WORLD.git ../ARCANA_P1R2_DOWNLOAD_NEW01
git -C ../ARCANA_P1R2_DOWNLOAD_NEW01 lfs install --local
git -C ../ARCANA_P1R2_DOWNLOAD_NEW01 lfs pull origin
sha256sum ../ARCANA_P1R2_DOWNLOAD_NEW01/p1r2_g48_history.tar.zst
/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract --archive ../ARCANA_P1R2_DOWNLOAD_NEW01/p1r2_g48_history.tar.zst --destination ../ARCANA_P1R2_RESTORE_NEW01 --report ../ARCANA_P1R2_RESTORE_NEW01_REPORT.json
```

Compare the archive hash to `fair_delivery_receipt.json`. Extraction verifies
each root inventory. The directly bound parent manifests are in each root's
preflight and postflight files. The repository contains the previous receipt
for restoring P1-B and the sealed G15-R archives when needed.
