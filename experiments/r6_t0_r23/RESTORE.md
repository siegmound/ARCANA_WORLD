# Restore R23 evidence

Use the R23 scientific checkout and the existing arcana-r6-linux runtime. The receipt pins the GitHub evidence commit, archive checksum and exact payload manifest under github_publication. The earlier FAIR LFS restore is recorded under evidence.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$HOME/miniforge3/envs/arcana-r6-linux/bin:$PATH"
export PYTHONPATH="$PWD/src" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r23-20261210-new01 \
  https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
test "$(git -C "$d/evidence" rev-parse HEAD)" = 3725746cec00eb9b98bbb57dd814f21bc2bf54b3
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
git -C "$d/evidence" lfs fsck
test "$(sha256sum "$d/evidence/r23.tar.zst" | cut -d' ' -f1)" = 7f99938d47d6d583a6777d4ad8e75b1f588c54aa4ceb0c758d4ab8b789893093
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r23.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
python experiments/r6_t0_r23/verify.py "$d/unpacked/R6_T0_P1R23_20261210_NEW01"
```

Offline replay uses aspect_cycles.py with the R22 aspect_uniform_NEW03 case, aspect_live.py with the restored R23 aspect_native_control case, nemo_initial.py with the verified R21 root, and t0_check.py with the FAIR base containing restored R11, R12, R20 and R22 deliveries. Each consumes a new output path. For T0 place the verified R21 GSW 3.6.23 wheel in an isolated import directory and add it to PYTHONPATH. Native rebuild requires the local ASPECT contract with resolved paths and the existing private runtime. The published contract retains the hashes by file name. The completed R23 native allocation was one manufactured control. Any new execution needs its own campaign and budget.
