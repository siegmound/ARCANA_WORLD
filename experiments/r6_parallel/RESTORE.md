# Ripristino e riproduzione FAIR

Per l'archivio servono Git LFS, `zstd`, Python ≥3.12 e accesso al repository. Usare un nuovo percorso per l'estrazione.

```bash
set -euo pipefail
where="$(mktemp -d)"
remote=https://github.com/siegmound/ARCANA_WORLD.git
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-fair-parallel-20261129-new01 "$remote" "$where/evidence"
git -C "$where/evidence" lfs install --local
git -C "$where/evidence" lfs pull origin
(cd "$where/evidence" && sha256sum -c SHA256SUMS)
git clone --single-branch --branch r6/g36r2-fair-repair-20261127 "$remote" "$where/code"
python3 "$where/code/experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py" extract \
  --archive "$where/evidence/fair_parallel.tar.zst" \
  --destination "$where/extracted" --report "$where/verification.json"
cat "$where/verification.json"
```

Per ricostruire le campagne su FAIR dalla radice della copia sperimentale, predisporre una directory nuova. L'ambiente Python e i manifest parent sono quelli fissati in R3. Le finestre CPU da 64 core sono sequenziali.

```bash
export PYTHONDONTWRITEBYTECODE=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
work="$(mktemp -d)"
mkdir "$work"/{P1,G48,G48_small,G48_full,History,GPU,Sources}
runner=experiments/r6_parallel
timeout 1500 "$py" "$runner/p1.py" "$work/P1"
taskset -c 12,28,44,60 timeout 200 "$py" "$runner/science.py" "$work/Sources"
taskset -c 60 timeout 60 "$py" "$runner/volume_check.py" "$work/Sources"
taskset -c 10-11,26-27,42-43,58-59 timeout 450 "$py" "$runner/g48_sparse.py" "$work/G48_small" 6,13,20
taskset -c 10-11,26-27,42-43,58-59 timeout 450 "$py" "$runner/g48_sparse.py" "$work/G48" 20,48,192
timeout 240 "$py" "$runner/g48_sparse.py" "$work/G48_full" 48
timeout 240 "$py" "$runner/history.py" "$work/History"
taskset -c 12,28,44,60 timeout 90 "$py" "$runner/partition.py" "$work/G48/partition.json"
nvcc -O3 -std=c++17 -arch=sm_120 "$runner/probe.cu" -o "$work/GPU/probe"
export CUDA_DEVICE_ORDER=PCI_BUS_ID
CUDA_VISIBLE_DEVICES=GPU-997952ab-7c1c-6a29-d235-a4e715eae2b7 timeout 180 taskset -c 46 "$work/GPU/probe" >"$work/GPU/device0.csv" &
gpu0=$!
CUDA_VISIBLE_DEVICES=GPU-b3097c36-4ce4-de1c-e900-df0b0440756a timeout 180 taskset -c 62 "$work/GPU/probe" >"$work/GPU/device1.csv" &
gpu1=$!
wait "$gpu0"
wait "$gpu1"
"$py" "$runner/summarize.py" "$work"
"$py" "$runner/verify_parents.py" "$work/PARENTS.json"
"$py" -m pytest -p no:cacheprovider -q "$runner/test_parallel.py" experiments/r6_r3/test_r3.py
```

Il comando a maschera limitata per G48 conserva le decisioni di ammissione della finestra da otto core. Le misure G48 a 16–64 core provengono dalla finestra esclusiva `G48_full`. I test su dispositivi diversi selezionano gli UUID inventariati. L'archivio ripristina le evidenze e i checkpoint byte per byte. Questi comandi non avviano ASPECT.
