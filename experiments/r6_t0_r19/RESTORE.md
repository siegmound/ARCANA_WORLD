# Ripristino R19 su FAIR

Dal checkout R19 con `arcana-r6-linux`:

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
suite=experiments/r6_t0_r19
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r19-20261130-new01 https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r19.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
export ARCANA_R19_RESTORE_ROOT="$d/unpacked/R6_T0_P1R19_20261130_NEW01"
"$py" "$suite/verify.py" "$ARCANA_R19_RESTORE_ROOT"
"$py" -m pytest -q -p no:cacheprovider "$suite/test_r19.py"
```

Per ricalcolare la matrice T0 dai bundle verificati, usare `initial_world.py OUT R11 R12 R13 R16`. La prova solver si riproduce con `run_mpi.sh OUT R11 R12 R13 R15 R16 R18`; applicare il postflight con `postflight_mpi.sh OUT R11 R12 R13 R15 S5 R12_FAIR_RUNTIME`. Ogni percorso di output della prova deve essere nuovo. Il bundle omette copie degli operatori o modi 496 ripristinabili dai genitori per digest, e i binari di compilazione locali.

Per il raffinamento usare `PYTHONPATH=src python refinement_coupon.py OUT R18 R16_SURFACE_RUNTIME`. Il percorso di prova risolve il checkpoint tramite le API del core. Per il coupon Beyer usare `beyer_coupon.py FIGSHARE_V3_JSON RANGE_0_131071 OUT` con h5py 3.14.0, il primo range verificato in R18 e il budget congelato R19. Lʼhash MD5 dellʼintero blob è il valore del catalogo. Il report verifica gli intervalli effettivamente acquisiti.
