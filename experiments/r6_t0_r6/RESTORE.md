# Ripristino P1-R6, P2-R1, G48-S5 e P3-R1

Servono accesso al repository, Git LFS, zstd e Python ≥3.12. Il receipt collega il commit del bundle ai digest dell'archivio e del manifest.

```bash
set -euo pipefail
dest="$(mktemp -d)"
url=https://github.com/siegmound/ARCANA_WORLD.git
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r6-g48s5-20261129-new01 "$url" "$dest/evidence"
git -C "$dest/evidence" lfs install --local
git -C "$dest/evidence" lfs pull origin
(cd "$dest/evidence" && sha256sum -c SHA256SUMS)
git clone --single-branch --branch r6/g36r2-fair-repair-20261127 "$url" "$dest/code"
helper="$dest/code/experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py"
python3 "$helper" extract --archive "$dest/evidence/t0_p1r6_p2r1_g48s5_p3r1.tar.zst" \
  --destination "$dest/extracted" --report "$dest/verification.json"
cat "$dest/verification.json"
```

I test delle implementazioni estratte usano l'ambiente scientifico R6. I runner di riproduzione completi per gli inventari, P2 e P3 richiedono anche le evidenze parent FAIR indicate nei loro moduli. Usare una directory nuova per ciascuna riproduzione.

```bash
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
root="$dest/extracted/R6_T0_P1R6_P2R1_G48S5_P3R1_20261129_NEW01"
cd "$root/code_snapshot"
"$py" -m pytest -p no:cacheprovider -q \
  experiments/r6_t0_r6/test_r6.py experiments/r6_t0_r5/test_r5.py \
  experiments/r6_t0_r4/test_r4.py experiments/r6_parallel/test_parallel.py experiments/r6_r3/test_r3.py
```

Per la riproduzione MPI su FAIR, riutilizzare l'ambiente isolato R5. In sua assenza, creare un venv temporaneo con le stesse versioni. I file oracle dell'archivio sono input verificati separatamente dal runner distribuito.

```bash
mpi=/tmp/arcana-r5-mpi-venv
if [ ! -x "$mpi/bin/mpiexec" ]; then
  mpi="$dest/mpi"
  "$py" -m venv --system-site-packages "$mpi"
  "$mpi/bin/python" -m pip install --no-deps mpi4py==4.1.1 mpich==4.3.2
fi
export PATH="$mpi/bin:$PATH" LD_LIBRARY_PATH="$mpi/lib:${LD_LIBRARY_PATH:-}"
cd "$dest/code"
runner=experiments/r6_t0_r6
mkdir "$dest/replay_mpi"
for n in 1 2 4 8; do
  for base in 2 4; do
    taskset -c 4-5,20-21,36-37,52-53 timeout 270 "$mpi/bin/mpiexec" -launcher fork -n "$n" \
      "$mpi/bin/python" "$runner/distributed.py" "$root/oracle" "$dest/replay_mpi/${base}_${n}.json" "$base"
  done
  taskset -c 4-5,20-21,36-37,52-53 timeout 240 "$mpi/bin/mpiexec" -launcher fork -n "$n" \
    "$mpi/bin/python" "$runner/distributed.py" "$root/oracle_full" "$dest/replay_mpi/full_${n}.json" 4 strict
done
taskset -c 4-5,20-21,36-37,52-53 timeout 60 "$mpi/bin/mpiexec" -launcher fork -n 2 \
  "$mpi/bin/python" "$runner/negative_mpi.py" "$dest/replay_mpi/negative.json"
```

Il provider pMELTS usa alphaMELTS 2.3.2 Linux x86_64 sotto AGPL-3.0. Il binario va ottenuto separatamente dalla release ufficiale. Il pin include lo SHA256, la composizione e il dominio delle prove. Con il percorso della release estratta e tinynumpy 1.2.1 in un ambiente isolato, eseguire `PYTHONPATH="$melts_path:$tiny_numpy_path" "$py" "$runner/pmelts_run.py" "$dest/pmelts.json"` e ripetere con `"$dest/pmelts_edges.json" edges`. [Release ufficiale](https://github.com/magmasource/alphaMELTS/releases/tag/v2.3.2)

Per rigenerare i controlli Komabayashi e i fixture senza calcolo radiale, usare `"$py" "$runner/komabayashi.py" "$dest/komabayashi.json"`, `"$py" "$runner/inventory.py" "$dest/inventory.json"`, `"$py" "$runner/thermal.py" "$dest/thermal.json"` e `"$py" "$runner/p3.py" "$dest/p3"`. Il ripristino P3 verifica i byte del checkpoint sigillato. Il suo runner non invoca ASPECT.
