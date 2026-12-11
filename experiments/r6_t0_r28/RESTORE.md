# Restore R28 evidence

Use an R28 scientific checkout and the qualified `arcana-r6-linux` environment.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$HOME/miniforge3/envs/arcana-r6-linux/bin:$PATH"
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch evidence/r6-t0-p1r28-20261211-new01 \
  https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
test "$(git -C "$d/evidence" rev-parse HEAD)" = 3f87a799f3390e36e0378b100ba6ebdc2a510367
test -z "$(find "$d/evidence/.git/lfs/objects" -type f 2>/dev/null || true)"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
git -C "$d/evidence" lfs fsck
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r28.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
PYTHONPATH="$PWD/src:$PWD" python experiments/r6_t0_r28/verify.py \
  "$d/unpacked/R6_T0_P1R28_20261211_NEW01"
```

For FAIR, verify `r28-fair.tar.zst` against [receipt.json](receipt.json), extract into a fresh destination and run the same verifier with `--fair`. This reopens the raw and derived state histories on the previous and current branches, checks lineage and spatial discovery, and verifies raw artifact identities.

Use fresh report paths for offline analysis. `diabatic_audit.py` takes the restored FAIR root and a report target, with the qualified R27 control and source custody. `atmosphere.py` also takes the restored FAIR root and a new target, with the pinned R12/R22/R25/R27 archives. For `aspect_audit.py` pass the restored selected ASPECT case and fresh JSON and NPZ outputs. Rank comparisons take a fourth argument for the retained rank-one NPZ. Use the same environment and existing source authorities for the Deep and cryosphere scripts.
