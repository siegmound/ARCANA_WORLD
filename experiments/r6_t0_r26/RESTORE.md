# Restore R26 evidence

Use an R26 scientific checkout with the isolated `arcana-r6-linux` runtime. The 17-member GitHub extract and the 387-member FAIR archive bind separate manifests. The FAIR archive contains complete native diagnostics and RAW-FIRST histories.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$HOME/miniforge3/envs/arcana-r6-linux/bin:$PATH"
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch evidence/r6-t0-p1r26-20261211-new01 \
  https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
test "$(git -C "$d/evidence" rev-parse HEAD)" = e8fe7dfd8ea2ec8a9710d2ae88c761868218f6bd
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
git -C "$d/evidence" lfs fsck
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r26.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
python experiments/r6_t0_r26/verify.py "$d/unpacked/R6_T0_P1R26_20261211_NEW01"
```

With the FAIR archive use the same extractor and verifier, checking the FAIR SHA256 and manifest from [receipt.json](receipt.json). Use fresh output filenames for the offline ASPECT and ExoPlaSim re-audits. `aspect_audit.py` takes the restored R26 ASPECT case and original R23 control case, plus report and residual NPZ paths. `exo_compare.py` takes the restored FAIR root and report path. A qualified reproduction also needs the pinned local ExoPlaSim initializer source to verify the mapped causal chain.

Use the authenticated R25 GitHub `feasibility_v2.json` for `gsw_scope.py`, followed by `energy.py` with that R25 root, retained R11/R12/R22 parents and the R26 property certificate. Use the existing GSW 3.6.23 wheel on `PYTHONPATH`. `nemo_runtime.py` audits the R21 private runtime without launching native code. These commands do not execute any engine.
