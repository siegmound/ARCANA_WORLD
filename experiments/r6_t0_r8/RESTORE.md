# Ripristino della campagna R8 su FAIR

Usare Git LFS, zstd e Python FAIR R6. Estrarre e riprodurre in cartelle nuove.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
d="$(mktemp -d)"
url=https://github.com/siegmound/ARCANA_WORLD.git
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch --branch evidence/r6-t0-p1r8-g49-20261129-new01 "$url" "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
cd /home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_G36R2_DEV
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
r=experiments/r6_t0_r8
ev="$(realpath ../ARCANA_WORLD_EVIDENCE/R6)"
r6="$ev/R6_T0_P1R6_P2R1_G48S5_P3R1_20261129_NEW01"
r7="$ev/R6_T0_P1R7_P2R2_G49_P3R2_20261129_NEW01"
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract --archive "$d/evidence/r8.tar.zst" --destination "$d/restore" --report "$d/verification.json"
"$py" "$r/radial_fixtures.py" "$d/radial.json"
"$py" "$r/stocks.py" "$d/stocks.json"
"$py" "$r/coupons.py" "$d/coupons" "$r7" "$d/stocks.json"
"$py" "$r/authority.py" "$d/authority.json" .. "$ev/R6_G43_T0_MANTLE_HANDOFF_NEW01"
"$py" "$r/coverage.py" "$d/coverage.json" "$ev/R6_T0_R7_RAW_SOURCES_20261129_NEW01" "$r7"
"$r/g49/run.sh" "$d/native"
"$py" "$r/g49/compare.py" "$d/native" "$r6" "$d/one_rank.json"
"$r/g49/run_mpi.sh" "$d/native" "$d/mpi" "$d/one_rank.json"
"$r/g49/run_audit.sh" "$d/native" "$d/mpi" "$d/audited"
"$py" "$r/g49/compare.py" "$d/audited" "$r6" "$d/mpi.json" mpi
"$py" -m pytest -q -p no:cacheprovider "$r/test_r8.py" experiments/r6_t0_r7/test_r7.py experiments/r6_t0_r6/test_r6.py experiments/r6_t0_r5/test_r5.py experiments/r6_t0_r4/test_r4.py experiments/r6_parallel/test_parallel.py experiments/r6_r3/test_r3.py
```

I diagnostici opzionali usano il quarto argomento blocks per 62 celle/2 rank e refine per 496 celle/2 rank, nella stessa ABI. Le campagne atomistiche, il radiale planetario e il restart restano chiusi. [Fe–Ni](https://zenodo.org/records/20534802) · [RTpress](https://zenodo.org/records/17417017)
