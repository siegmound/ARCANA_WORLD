# Ripristino P1-R4 e G48-S3

Usare Python ≥3.12, Git LFS, zstd e accesso al repository. L'estrazione verifica ogni file contro il manifest.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
dest="$(mktemp -d)"
url=https://github.com/siegmound/ARCANA_WORLD.git
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r4-g48s3-20261129-new01 "$url" "$dest/evidence"
git -C "$dest/evidence" lfs install --local
git -C "$dest/evidence" lfs pull origin
(cd "$dest/evidence" && sha256sum -c SHA256SUMS)
git clone --single-branch --branch r6/g36r2-fair-repair-20261127 "$url" "$dest/code"
python3 "$dest/code/experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py" extract \
  --archive "$dest/evidence/t0_p1r4_g48s3.tar.zst" --destination "$dest/extracted" \
  --report "$dest/verified.json"
cat "$dest/verified.json"
```

Per ripetere su FAIR usare l'ambiente Python e i provider fissati nel branch. L'installazione temporanea di xlrd riguarda esclusivamente il lettore dei fogli Excel. I runtime scientifici restano quelli sigillati.

```bash
cd "$dest/code"
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
runner=experiments/r6_t0_r4
root="$(mktemp -d)"
mkdir "$root"/{mantle,g48,sources}
cp "$dest/extracted/R6_T0_P1R4_G48S3_20261129_NEW01/sources/"{PMC.json,*.xls} "$root/sources/"
"$py" -m pip install --no-deps --target "$root/xlrd" xlrd==2.0.2
taskset -c 0-3,16-19,32-35,48-51 timeout 720 "$py" "$runner/mantle.py" "$root/mantle"
taskset -c 0-1,16-17,32-33,48-49 timeout 120 "$py" "$runner/refine.py" "$root/mantle"
taskset -c 4-7,20-23,36-39,52-55 timeout 700 "$py" "$runner/manufactured.py" "$root/g48"
(ulimit -v 10485760; taskset -c 4-7,20-23,36-39,52-55 timeout 180 "$py" "$runner/isotropic.py" "$root/g48/isotropic_retry.json")
PYTHONPATH="$root/xlrd" "$py" "$runner/iron.py" "$root/sources"
"$py" "$runner/closure.py" "$root"
"$py" "$runner/adjudicate.py" "$root"
"$py" -m pytest -p no:cacheprovider -q "$runner/test_r4.py" experiments/r6_parallel/test_parallel.py experiments/r6_r3/test_r3.py
```

Per ripetere il deposito HistoryStore predisporre il root nuovo come directory sorella del bundle parent FAIR verificato e usare `python experiments/r6_t0_r4/history_evidence.py ROOT` dopo l'adjudication. Il runner fallisce se manca il manifest parent previsto. Questi comandi non avviano MPI o ASPECT.
