# Ripristino R15 su FAIR

Il bundle include report, operatori derivati, sorgenti, contratti, log positivi e negativi e archivio HistoryStore sperimentale. Le distribuzioni terze e i prodotti temporanei di compilazione restano alle fonti o sul workspace FAIR.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
suite=experiments/r6_t0_r15
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r15-20261130-new01 https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
   --archive "$d/evidence/r15.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
a="$d/unpacked/R6_T0_P1R15_20261130_NEW01"
"$py" "$suite/verify.py" "$a"
"$py" -m pytest -q -p no:cacheprovider "$suite/test_r15.py"
```

Su FAIR, `quadrature.py OUT R11 R12` rigenera A/RHS indipendenti ai tre ordini e `rank_postflight.py OUT R11 R12 S5_EVIDENCE_ROOT` rilegge gli otto stati già archiviati. La slice si rigenera con `terrain_slice.py OUT SOURCE_WORKTREE SOURCE_VECTOR_PARTITION R11`. GSW richiede la wheel specificata in `gsw_contract.json`, con SHA256 verificato e installazione isolata senza dipendenze aggiuntive. Il runner statico è `ocean.py OUT R11 R12 R13_EXTRACTED`. Ogni OUT è nuovo. Le varianti GAMG archiviate rispettano le condizioni di stop delle rispettive sonde o solve.
