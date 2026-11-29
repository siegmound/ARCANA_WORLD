# Ripristino della campagna P1-R5 e G48-S4

Servono accesso al repository, Git LFS, zstd e Python ≥3.12. Estrarre in un percorso nuovo.

```bash
set -euo pipefail
where="$(mktemp -d)"
url=https://github.com/siegmound/ARCANA_WORLD.git
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r5-g48s4-20261129-new01 "$url" "$where/evidence"
git -C "$where/evidence" lfs install --local
git -C "$where/evidence" lfs pull origin
(cd "$where/evidence" && sha256sum -c SHA256SUMS)
git clone --single-branch --branch r6/g36r2-fair-repair-20261127 "$url" "$where/code"
python3 "$where/code/experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py" extract \
  --archive "$where/evidence/t0_p1r5_g48s4.tar.zst" --destination "$where/extracted" \
  --report "$where/verification.json"
cat "$where/verification.json"
```

Per riprodurre le prove su FAIR, partire dal branch verificato e predisporre un nuovo root. I provider BurnMan vengono letti dai parent sigillati. L'installazione MPI avviene nel solo ambiente temporaneo.

```bash
cd "$where/code"
export PYTHONDONTWRITEBYTECODE=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
work="$(mktemp -d)"
runner=experiments/r6_t0_r5
mkdir "$work"/{mantle,g48,iron}
taskset -c 0-3,16-19,32-35,48-51 timeout 260 "$py" "$runner/mantle_edges.py" "$work/mantle/edges.json"
taskset -c 8-9,24-25,40-41,56-57 timeout 120 "$py" "$runner/kf.py" "$work/iron/kf.json"
"$py" "$runner/doro_check.py" "$work/iron/doro_pressure_integral.json"
"$py" "$runner/heat.py" "$work/heat_fixture.json"
(ulimit -v 12582912; taskset -c 4-7,20-23,36-39,52-55 timeout 650 "$py" "$runner/amr.py" "$work/g48")
"$py" -m venv --system-site-packages "$work/mpi"
"$work/mpi/bin/python" -m pip install --no-deps mpi4py==4.1.1 mpich==4.3.2
export PATH="$work/mpi/bin:$PATH" LD_LIBRARY_PATH="$work/mpi/lib:${LD_LIBRARY_PATH:-}"
for n in 1 2 4 8; do
  taskset -c 10-11,26-27,42-43,58-59 timeout 75 "$work/mpi/bin/mpiexec" -launcher fork -n "$n" \
     "$work/mpi/bin/python" "$runner/mpi_run.py" "$work/g48" "$work/g48/mpi_$n.json"
done
"$py" -m pytest -p no:cacheprovider -q "$runner/test_r5.py" experiments/r6_t0_r4/test_r4.py \
  experiments/r6_parallel/test_parallel.py experiments/r6_r3/test_r3.py
```

Il runner MPI controlla il gate già calcolato e abortisce se non è ammesso. La prova è sintetica e non usa ASPECT. Il confronto della tabella PALEOS può essere rigenerato con il file standard Fe della versione esatta, scaricato dalla fonte con MD5 fissato.

```bash
curl -fL 'https://zenodo.org/records/20084812/files/paleos_iron_eos_table_pt.dat?download=1' -o "$work/iron/paleos.dat"
"$py" "$runner/source_audit.py" tables "$work/iron/paleos.dat" "$work/iron/independent_sources.json"
```

I PDF con ridistribuzione incerta sono rappresentati da identificatore, digest ove disponibile e risultati numerici. Le porzioni dei dati disponibili sotto CC BY sono attribuite nell'handoff. Il tentativo storico di ricalcolo Excel è conservato come esito negativo.
