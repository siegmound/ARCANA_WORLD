# Ripristino R14 su FAIR

Il bundle include sorgenti, contratti, snapshot, esiti negativi, matrici della gerarchia e report con manifest esatto. I prodotti transitori CMake e gli artefatti terzi non redistribuiti restano sul workspace FAIR o alle fonti indicate.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
suite=experiments/r6_t0_r14
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
    --branch evidence/r6-t0-p1r14-g49r7-20261130-new01 https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
    --archive "$d/evidence/r14.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
a="$d/unpacked/R6_T0_P1R14_G49R7_20261130_NEW01"
"$py" "$suite/verify.py" "$a"
"$py" -m pytest -q -p no:cacheprovider "$suite"/test_r14.py experiments/r6_t0_r13/test_r13.py
```

Per riprodurre l'audit fisico statico su FAIR, usare `thermal_check.py OUT G43 R13_LFS_EXTRACTED` e per i sei fit usare `isotopes.py OUT R12`. La replica del certificato GAMG usa `run_g49.sh OUT R13_WIP/pc_retry R13_LFS_EXTRACTED/MANIFEST.json certify`, poi `hierarchy.py OUT OUT_CERTIFICATE_DIR`. L'opzione `certify` termina dopo la sonda. Il percorso `staged` ammette il MINRES sintetico solo dopo una sonda valida e conserva il codice di errore se il residuo supera il limite. Usare destinazioni nuove.
