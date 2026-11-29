# Ripristino R13 su FAIR

Il bundle contiene output WIP e di ripresa, build source, log e tentativi negativi. Il manifest segnala i prodotti temporanei CMake omessi. Potenziale Sun e materiali esterni a licenza incerta sono esclusi.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$PATH"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
suite=experiments/r6_t0_r13
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r13-g49r6-20261129-new01 https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r13.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
a="$d/unpacked/R6_T0_P1R13_G49R6_20261129_NEW01"
"$py" "$suite/verify.py" "$a/wip" "$a/resume" "$d/surface-verified"
"$py" -m pytest -q -p no:cacheprovider "$suite/test_r13.py"
```

Per verificare di nuovo il postflight, usare `run_postflight.sh OUT WIP R11 R12 S5_ORACLE_FULL` con i genitori FAIR già identificati dai loro manifest e col binario R12 compilato nell'ambiente locale. Il runner rilegge i vettori salvati. `run_amg_probe.sh OUT WIP/pc_retry` ricompila soltanto la diagnostica GAMG, usa quattro rank e termina dopo l'audit di azione. `static_audit.py OUT WIP/surface_retry R11 R12 R8 G43 RESUME/reduced.json` decodifica indipendentemente HistoryStore e ricalcola verifiche di superficie, ledger e colonne. Ogni OUT è un percorso nuovo. Il bundle include il log dei 64 test e l'inventario WIP originale.
