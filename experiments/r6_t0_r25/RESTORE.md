# Restore R25 evidence

Use an R25 scientific checkout and the qualified `arcana-r6-linux` runtime. The published 14-member GitHub extract and the 77-member FAIR custody archive have independent manifests and archive hashes.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$HOME/miniforge3/envs/arcana-r6-linux/bin:$PATH"
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch evidence/r6-t0-p1r25-20261211-new01 \
  https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
test "$(git -C "$d/evidence" rev-parse HEAD)" = dff6f07bb7894fa1e01737131c587d3b50b3ab12
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
git -C "$d/evidence" lfs fsck
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r25.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
python experiments/r6_t0_r25/verify.py "$d/unpacked/R6_T0_P1R25_20261211_NEW01"
```

For FAIR use the same commands with the local FAIR archive and compare its independent digest and embedded manifest to `receipt.json`. Its complete offline receipts include the rejected inherited GSW pressure-envelope attempt and the intermediate import failure.

For numerical recomputation, use `feasibility.py ARCANA_BASE R24_FAIR_RESTORED_ROOT NEW_REPORT`, with the pinned GSW 3.6.23 wheel on `PYTHONPATH` and the authenticated R11, R12, R20, R22 and R23 parents staged in their retained `ARCANA_R6_T0_R*_DELIVERY_NEW01/extracted` directories. Use `nemo_preflight.py NEMO_SOURCE_ROOT R21_RESTORED_ROOT NEW_REPORT` with the exact source commit. Reproduce `history.json` using R24 `exchange_preflight.py R22_RESTORED_EXCHANGE NEW_REPORT` and the scientific checkout's `src` import path. The historical tests are the exact R24 scoped regressions. Use fresh output filenames. No command here runs a native provider.
