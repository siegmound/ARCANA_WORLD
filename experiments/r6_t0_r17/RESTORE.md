# Ripristino R17 su FAIR

Dal checkout R17 con `arcana-r6-linux`:

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
suite=experiments/r6_t0_r17
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r17-20261130-new01 https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r17.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
export ARCANA_R17_RESTORE_ROOT="$d/unpacked/R6_T0_P1R17_20261130_NEW01"
"$py" "$suite/verify.py" "$ARCANA_R17_RESTORE_ROOT"
"$py" -m pytest -q -p no:cacheprovider "$suite/test_r17.py"
```

Per ripetere lʼintegrazione sperimentale, usare i bundle verificati R15 e R16 e la wheel Fastscapelib fissata in R16. Eseguire `PYTHONPATH=src python integration.py OUT R15 R16 R16_SURFACE_RUNTIME` con OUT nuovo. Il supervisor genera identità temporanee per i job e lʼordine del conflitto concorrente può variare. `capabilities.py ROOT R13 R15 R16 [CACHE_RADICI...]` legge il report BoomerAMG già in ROOT e i tre bundle sigillati. La sonda MPI è riproducibile su FAIR con `run_solver.sh OUT R13 R15 R16`. Gli input KLB-1 e il cache climatico assente sono registrati nel report di preflight. Nessun download integrale di dataset climatologici è necessario per il ripristino delle evidenze.
