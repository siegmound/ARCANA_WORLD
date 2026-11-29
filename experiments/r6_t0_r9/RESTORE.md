# Ripristino R9

Servono Git LFS, zstd, l'ambiente FAIR R6 e il branch sperimentale. Il bundle contiene matrici binarie PETSc, stati, output dei tentativi falliti e copia del codice.

```bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
d="$(mktemp -d)"
url=https://github.com/siegmound/ARCANA_WORLD.git
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch --branch evidence/r6-t0-p1r9-g49r2-20261129-new01 "$url" "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
cd /home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_G36R2_DEV
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
ev="$(realpath ../ARCANA_WORLD_EVIDENCE/R6)"
r=experiments/r6_t0_r9
r8="$ev/R6_T0_P1R8_RADIAL_G49_20261129_NEW01"
r6="$ev/R6_T0_P1R6_P2R1_G48S5_P3R1_20261129_NEW01"
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract --archive "$d/evidence/r9.tar.zst" --destination "$d/unpacked" --report "$d/check.json"
"$py" "$r/r9_manufactured.py" "$d/radial.json"
"$py" "$r/authorities.py" "$d/geography.json" . ../ARCANA_WORLD_R6_C11A_VERIFY.a7voPe "$ev/R6_G43_T0_MANTLE_HANDOFF_NEW01"
"$py" "$r/speciation.py" "$r8" "$d/speciation.json"
"$py" "$r/tracers.py" "$d/trace" "$d/speciation.json" "$d/geography.json"
"$py" "$r/providers.py" "$d/providers.json" "$ev/R6_T0_R9_RAW_REFERENCE_20261129_NEW01" "$r8"
"$r/g49/run.sh" "$d/native"
"$r/g49/run.sh" "$d/wide" wide
"$py" "$r/g49/operator_audit.py" "$d/native" "$r6/oracle_full" "$d/operators.json"
"$py" -m pytest -q -p no:cacheprovider "$r/test_r9.py" experiments/r6_t0_r8/test_r8.py experiments/r6_t0_r7/test_r7.py experiments/r6_t0_r6/test_r6.py experiments/r6_t0_r5/test_r5.py experiments/r6_t0_r4/test_r4.py experiments/r6_parallel/test_parallel.py experiments/r6_r3/test_r3.py
```

Per il prototipo di metadati usare l'ambiente MPI locale FAIR e i rank previsti da g49/topology_pin.json. Acquisire i riferimenti grezzi Wei e Sun dagli URL in core_pin.json e verificare i digest in sources/provider_audit.json, estraendo sciadv.adu1998_sm.pdf dal supplemento. I file grezzi sono conservati separatamente da questa consegna.
