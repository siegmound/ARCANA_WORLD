# Ripristino R18 su FAIR

Dal checkout R18 con `arcana-r6-linux`:

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
suite=experiments/r6_t0_r18
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r18-20261130-new01 https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r18.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
export ARCANA_R18_RESTORE_ROOT="$d/unpacked/R6_T0_P1R18_20261130_NEW01"
"$py" "$suite/verify.py" "$ARCANA_R18_RESTORE_ROOT"
"$py" -m pytest -q -p no:cacheprovider "$suite/test_r18.py"
```

Per ripetere il replay sperimentale usare `PYTHONPATH=src python checkpoint_demo.py OUT R15 R17 R16_SURFACE_RUNTIME` con i parent estratti e la wheel Fastscapelib verificata. Per il controllo della ratifica usare `activation.py R16 OUT.json`. La prova FGMRES usa `run_fgmres.sh OUT R13 R15 R16 R17 R12` e la revisione del vettore usa `run_postflight.sh OUT R11 R12 R13 R15 S5 R12_FAIR_RUNTIME`. OUT è nuovo per il solver e già presente per il postflight.

Il binario BIOME4 sperimentale si ricostruisce con `build_biome4.sh SOURCE DEPS_USR OUT` sul commit fissato. I pacchetti FAIR sono elencati con SHA‑256 in `biome4_dependencies_final.sha256`. Estrarre il sysroot con `dpkg-deb -x` dopo verifica e passare la sottodirectory `usr`. Il digest è legato alla toolchain e ai path di debug del build. Il build script verifica il linking senza lanciare il modello. I range Beyer originali, il dataset intero e le dipendenze esterne sono acquisibili dalle fonti citate. I file esclusi e i tag temporanei sono documentati in `PACKAGING.json`.
