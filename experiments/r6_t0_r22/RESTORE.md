# Ripristino della campagna R22

Dal checkout R22 con il runtime `arcana-r6-linux`.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$PATH"
export PYTHONPATH="$PWD/src" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch evidence/r6-t0-p1r22-20261210-new01 \
  https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r22.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
python experiments/r6_t0_r22/verify.py "$d/unpacked/R6_T0_P1R22_20261210_NEW01"
```

Per ricalcolare i dossier senza eseguire motori usare `bind.py BASE OUT`, `nemo_ledger.py R21 OUT`, `aspect_audit.py CASE OUT` e `t0_review.py R20 R12 OUT`. I genitori devono provenire dai bundle sigillati. Il bundle conserva log e shard nativi, checkpoint, tutti gli esiti e la versione del launcher NEMO effettivamente eseguita. La confezione omette copie binarie duplicate e oggetti intermedi di compilazione.
