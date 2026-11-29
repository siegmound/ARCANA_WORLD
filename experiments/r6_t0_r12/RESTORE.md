# Ripristino R12 su FAIR

Il clone Git LFS contiene run riusciti, tentativi negativi, operatori PETSc, residui in precisione estesa e lo snapshot del codice. Il preprint ECAM si recupera alla fonte, con SHA256 in `physics_pin.json`.

```bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
d="$(mktemp -d)"
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch --branch evidence/r6-t0-p1r12-g49r5-20261129-new01 https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
cd /home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_G36R2_DEV
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
ev="$(realpath ../ARCANA_WORLD_EVIDENCE/R6)"
r11="$ev/R6_T0_P1R11_G49R4_20261129_NEW01"
r10="$ev/R6_T0_P1R10_G49R3_20261129_NEW01"
r8="$ev/R6_T0_P1R8_RADIAL_G49_20261129_NEW01"
s5="$ev/R6_T0_P1R6_P2R1_G48S5_P3R1_20261129_NEW01"
g43="$ev/R6_G43_T0_MANTLE_HANDOFF_NEW01"
suite=experiments/r6_t0_r12
source=../ARCANA_WORLD_R6_C11A_VERIFY.a7voPe
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract --archive "$d/evidence/r12.tar.zst" --destination "$d/unpacked" --report "$d/manifest.json"
cmp "$d/manifest.json" "$d/evidence/MANIFEST_RECEIPT.json"
r="$d/unpacked/R6_T0_P1R12_G49R5_20261129_NEW01"
"$py" "$suite/gravity.py" "$d/cert.json" . "$source" "$r11" ../ARCANA_UNIVERSE_CANON*v0_3_73*.zip
cmp "$d/cert.json" "$suite/certificate_CANON_R_G_SCOPE.json"
taskset -c 8,24,40 "$py" "$suite/ensemble.py" "$d/ensemble" "$r11" "$r8" "$d/cert.json"
curl -fLsS https://arxiv.org/pdf/2611.12919 -o "$d/ECAM.pdf"
taskset -c 8,24,40,56 "$py" "$suite/physics.py" "$d/physics.json" . "$source" "$r11" "$r8" "$g43" "$d/ensemble/ensemble.json" "$d/cert.json" "$d/ECAM.pdf"
taskset -c 10 "$py" "$suite/accuracy.py" "$d/accuracy.json" "$r11" "$r10" "$s5/oracle_full"
taskset -c 10 "$py" "$suite/mpi_check.py" "$d/mpi.json" "$r/mpi" "$s5"
taskset -c 11 "$py" "$suite/precond.py" "$d/precond.json" "$r11/s5_496" "$d/S5_S5_refined.npy" natural
"$py" -m pytest -q -p no:cacheprovider "$suite/test_r12.py" experiments/r6_t0_r11/test_r11.py experiments/r6_t0_r10/test_r10.py experiments/r6_t0_r9/test_r9.py experiments/r6_t0_r8/test_r8.py experiments/r6_t0_r7/test_r7.py experiments/r6_t0_r6/test_r6.py experiments/r6_t0_r5/test_r5.py experiments/r6_t0_r4/test_r4.py experiments/r6_parallel/test_parallel.py experiments/r6_r3/test_r3.py
```

Per ricompilare e rieseguire gli otto solve del programma associato, usare `"$suite/full.sh" "$d/rootfree" "$r11"` con l'ambiente MPI FAIR già qualificato. Per il precondizionatore distribuito usare `"$suite/pc_mpi.sh" "$d/gamg" "$r/mpi/buildsrc" "$r11/s5_496" "$r11/atlas_8" coarse`. I worker consumano gli shard locali. Gli output di confronto e diagnostica hanno scope sintetico e non contengono avanzamenti planetari.
