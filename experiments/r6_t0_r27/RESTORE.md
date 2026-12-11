# Restore R27 evidence

Use an R27 scientific checkout with the qualified `arcana-r6-linux` environment. The reviewed GitHub extract has 14 members. The separate FAIR archive includes the raw model output, all acquisition receipts and the experimental history store.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$HOME/miniforge3/envs/arcana-r6-linux/bin:$PATH"
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch evidence/r6-t0-p1r27-20261211-new01 \
  https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
test "$(git -C "$d/evidence" rev-parse HEAD)" = 3a0b8bc79579c26d72d8f56d039cdc6ea1834674
test -z "$(find "$d/evidence/.git/lfs/objects" -type f 2>/dev/null || true)"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
git -C "$d/evidence" lfs fsck
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r27.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
PYTHONPATH="$PWD/src:$PWD" python experiments/r6_t0_r27/verify.py \
  "$d/unpacked/R6_T0_P1R27_20261211_NEW01"
```

For FAIR, verify `r27-fair.tar.zst` against [receipt.json](receipt.json), extract into a fresh destination and run the same verifier with `--fair`. That mode also reopens the raw and derived history snapshots, verifies split/resume causal lineage and checks the raw artifact bytes bound in the history. Run `nemo_audit.py` and `exo_audit.py` with that restored root and fresh output paths for byte-identical scientific replay. For `aspect_operator.py`, use a writable copy of `aspect_native_launch`, supply its stdout from `run_logs/aspect_native_launch/STDOUT.txt` and use fresh report and NPZ paths. Use the existing verified GSW wheel and the authenticated IAPWS source in FAIR for `phase_energy.py`, with the same R12, R22, R25 and R26 parents. None of the offline verification commands launch a native provider.
