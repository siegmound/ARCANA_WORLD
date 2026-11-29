# Ripristino P1-R11 e G49-R4

Eseguire su FAIR dal worktree del branch sperimentale. I parent scientifici e il runtime già qualificato restano quelli delle campagne precedenti. Non è necessario ricompilare per controllare l'archivio.

```bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
d="$(mktemp -d)"
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch --branch evidence/r6-t0-p1r11-g49r4-20261129-new01 https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
cd /home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_G36R2_DEV
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
ev="$(realpath ../ARCANA_WORLD_EVIDENCE/R6)"
r8="$ev/R6_T0_P1R8_RADIAL_G49_20261129_NEW01"
r10="$ev/R6_T0_P1R10_G49R3_20261129_NEW01"
r6="$ev/R6_T0_P1R6_P2R1_G48S5_P3R1_20261129_NEW01"
g43="$ev/R6_G43_T0_MANTLE_HANDOFF_NEW01"
suite=experiments/r6_t0_r11
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract --archive "$d/evidence/r11.tar.zst" --destination "$d/unpacked" --report "$d/manifest.json"
cmp "$d/manifest.json" "$d/evidence/MANIFEST_RECEIPT.json"
r="$d/unpacked/R6_T0_P1R11_G49R4_20261129_NEW01"
"$py" "$suite/geography.py" "$d/geo" ../ARCANA_WORLD_R6_C11A_VERIFY.a7voPe "$g43"
taskset -c 8,24,40,56 "$py" "$suite/geo_stocks.py" "$d/LP" "$d/geo" "$r8" "$r10"
taskset -c 8,24,40,56 "$py" "$suite/marginals.py" "$d/marginals.json" "$d/LP/dossier.json" "$r8"
"$py" "$suite/constraints_audit.py" "$d/constraints.json" "$r/s5_496" "$r/g49_atlas/atlas.txt"
taskset -c 10 "$py" "$suite/oracle_compare.py" "$d/g49.json" "$r/s5_496" "$r/s5_62" "$r6/oracle_full" "$r10/g49"
cmp "$r/native_owner_retry/rootfree.petsc" "$r10/g49_csr_mpi/rank_8.txt.petsc"
mkdir "$d/ati"
for name in fig_data.zip source-code.tar.gz; do
  curl -fLsS "https://zenodo.org/records/21767490/files/$name?download=1" -o "$d/ati/$name"
done
"$py" "$suite/thermo.py" "$d/thermo.json" "$d/ati" "$g43" "$d/LP/dossier.json" "$r8" "$r10"
"$py" -m pytest -q -p no:cacheprovider "$suite/test_r11.py" experiments/r6_t0_r10/test_r10.py experiments/r6_t0_r9/test_r9.py experiments/r6_t0_r8/test_r8.py experiments/r6_t0_r7/test_r7.py experiments/r6_t0_r6/test_r6.py experiments/r6_t0_r5/test_r5.py experiments/r6_t0_r4/test_r4.py experiments/r6_parallel/test_parallel.py experiments/r6_r3/test_r3.py
```

Per riprodurre i metadati distribuiti, usare `/tmp/arcana-r5-mpi-venv` già qualificato su FAIR, con `LD_LIBRARY_PATH` che includa la sua directory `lib`. Per ogni rango 1/2/4/8, passare a `mpiexec -launcher fork -n N` il Python dello stesso ambiente, `atlas_mpi.py`, una cartella d'output vuota e `"$r/g49_atlas/atlas.txt"`. `native_owner.sh "$d/native_owner" "$r/atlas_8"` rigenera l'export C++ a 8 rank. `s5.py` ricostruisce gli operatori con i parametri `4` e `2` e non sovrascrive gli oracle storici.
