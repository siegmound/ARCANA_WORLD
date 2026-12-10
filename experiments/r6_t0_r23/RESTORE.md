# Restore R23 evidence

Use an R23 scientific checkout and the existing arcana-r6-linux runtime. The R23 receipt pins the evidence commit, archive checksum and exact payload manifest. The FAIR delivery has a local Git LFS remote at ARCANA_R6_T0_R23_DELIVERY_NEW01/lfs-origin.git. Its archive has a fresh local LFS restore result. GitHub delivery requires separate approval following the automatic review rejection.

```bash
set -euo pipefail
export PATH="$HOME/.local/arcana-git-lfs/bin:$HOME/miniforge3/envs/arcana-r6-linux/bin:$PATH"
export PYTHONPATH="$PWD/src" PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
delivery=$(realpath ../ARCANA_R6_T0_R23_DELIVERY_NEW01)
d=$(mktemp -d)
GIT_LFS_SKIP_SMUDGE=1 git clone --single-branch \
  --branch evidence/r6-t0-p1r23-20261210-new01 \
  "file://$delivery/lfs-origin.git" "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive "$d/evidence/r23.tar.zst" --destination "$d/unpacked" --report "$d/inventory.json"
cmp "$d/evidence/MANIFEST_RECEIPT.json" "$d/inventory.json"
python experiments/r6_t0_r23/verify.py "$d/unpacked/R6_T0_P1R23_20261210_NEW01"
```

Offline replay uses aspect_cycles.py with the R22 aspect_uniform_NEW03 case, aspect_live.py with the restored R23 aspect_native_control case, nemo_initial.py with the verified R21 root, and t0_check.py with the FAIR base containing restored R11, R12, R20 and R22 deliveries. Each consumes a new output path. For T0 place the verified R21 GSW 3.6.23 wheel in an isolated import directory and add it to PYTHONPATH. Native rebuild requires the captured ASPECT contract, its exact pins and the existing private runtime. The completed R23 native allocation was one manufactured control. Any new execution needs its own campaign and budget.
