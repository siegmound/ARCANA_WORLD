# Restore R24 evidence

Use an R24 scientific checkout with the isolated arcana-r6-linux runtime. The scientific receipt pins the reviewed GitHub extract and the separate FAIR archive. Only the subset described by the GitHub manifest is published.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$HOME/miniforge3/envs/arcana-r6-linux/bin:$PATH"
export PYTHONPATH="$PWD/src:$PWD" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch --depth 1 \
  --branch evidence/r6-t0-p1r24-20261211-new01 \
  https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
python - "$d/evidence" <<'PY'
import json, subprocess, sys
from pathlib import Path
r = json.loads(Path("experiments/r6_t0_r24/receipt.json").read_text())["github_publication"]
assert subprocess.check_output(["git", "-C", sys.argv[1], "rev-parse", "HEAD"], text=True).strip() == r["commit"]
PY
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
git -C "$d/evidence" lfs fsck
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r24.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
python experiments/r6_t0_r24/verify.py "$d/unpacked/R6_T0_P1R24_20261211_NEW01"
```

The same extractor and verifier accept the FAIR archive. Verify its independent manifest and archive digest from the receipt. For logged reruns, use the R23 FAIR native-control shards for aspect_mode.py, R21 PAPA and the R23 SP report for nemo_semantics.py, R21/R22 restores and the hash-pinned ExoPlaSim source for exo_lifecycle.py, the R22 exchange directory for exchange_preflight.py, and R11/R12/R20/R22 and the R23 FAIR witnesses for t0_closure.py. Install GSW 3.6.23 from the pinned R21 wheel in the isolated import path. Use a fresh output filename for each audit. All of these runners are offline, and R24 does not authorize new native runs.
