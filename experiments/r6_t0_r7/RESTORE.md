# Ripristino della campagna R7

Usare Git LFS e Python ≥3.12. Gli hash del manifest, del bundle e dei due commit sono nel receipt. Per ripetere le prove su FAIR usare una nuova root.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
d="$(mktemp -d)"
repo=https://github.com/siegmound/ARCANA_WORLD.git
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch \
  --branch evidence/r6-t0-p1r7-g49-20261129-new01 "$repo" "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
cd /home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_G36R2_DEV
exp=experiments/r6_t0_r7
ev="$(realpath ../ARCANA_WORLD_EVIDENCE/R6)"
arch=experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py
"$py" "$arch" extract --archive "$d/evidence/r7.tar.zst" --destination "$d/unpack" \
  --report "$d/verification.json"
"$py" "$exp/r7_science.py" "$d/science.json"
"$py" "$exp/inventory_cases.py" "$d/inventory.json"
PYTHONPATH="$ev/R6_T0_P1B_RADIAL_REFERENCE_20261129_NEW01/runtime/dependencies" \
  "$py" "$exp/subsystem.py" "$d/subsystem" "$ev/R6_G43_T0_MANTLE_HANDOFF_NEW01" \
  "$ev/R6_P1R2_COMPLETE_PROVIDERS_20261129_NEW01/runtime/burnman-2.1"
"$exp/g49/run_kernel.sh" "$d/g49" "$ev/R6_T0_P1R6_P2R1_G48S5_P3R1_20261129_NEW01"
"$py" -m pytest -p no:cacheprovider -q "$exp/test_r7.py" experiments/r6_t0_r6/test_r6.py \
  experiments/r6_t0_r5/test_r5.py experiments/r6_t0_r4/test_r4.py \
  experiments/r6_parallel/test_parallel.py experiments/r6_r3/test_r3.py
```

I file originali Fe–Ni e RTpress sono acquisiti e verificati su FAIR. Per ricostruirli fuori da FAIR scaricare dai record Zenodo i tre ZIP e `Readme.md` Fe–Ni, più i quattro campi liquidi elencati in `source_addendum.json`. Gli hash di origine sono nei metadati API in `sources/`. Inserire i file in una directory comune e usare `source_audit.py <nuovo-output-in-sources> <cartella-file>` e `compare_fe.py <Fe.zip> <nuovo-output>`. Il percorso di `source_audit.py` richiede che `zenodo.json` e `rtpress.json` siano accanto al file di output. Il bundle porta inventari, digest, statistiche e controlli numerici. Le licenze CC BY 4.0 sono registrate nei metadati dei depositi. [Fe–Ni](https://zenodo.org/records/20534802) · [RTpress](https://zenodo.org/records/17417017)
