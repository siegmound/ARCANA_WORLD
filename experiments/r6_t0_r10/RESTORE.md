# Ripristino R10 e G49-R3

Il bundle contiene gli output PETSc, le build private, le diagnostiche fallite, il dossier e un manifest con SHA256 di ogni file. Il potenziale Sun e gli originali Wei si recuperano alle rispettive fonti. Gli SHA Wei sono in `wei_pin.json`. Il riferimento Sun è il file NIST `2024--Sun-Y--Fe-Ni--LAMMPS--ipr1` `Fe-Ni.eam.fs`, SHA256 `5687c29df24a284b93ee97d8ae1963c601e7d0ad5ac1f70ea7b5780d6947399e`. Nessuna esecuzione LAMMPS è richiesta.

```bash
set -euo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
d="$(mktemp -d)"
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --single-branch --branch evidence/r6-t0-p1r10-g49r3-20261129-new01 https://github.com/siegmound/ARCANA_WORLD.git "$d/evidence"
git -C "$d/evidence" lfs install --local
git -C "$d/evidence" lfs pull origin
(cd "$d/evidence" && sha256sum -c SHA256SUMS)
cd /home/jlpfritas/HPC-POMDP/Arcana/ARCANA_WORLD_G36R2_DEV
py=/home/jlpfritas/miniforge3/envs/arcana-r6-linux/bin/python
ev="$(realpath ../ARCANA_WORLD_EVIDENCE/R6)"
r8="$ev/R6_T0_P1R8_RADIAL_G49_20261129_NEW01"
r9="$ev/R6_T0_P1R9_G49R2_20261129_NEW01"
oracle="$ev/R6_T0_P1R6_P2R1_G48S5_P3R1_20261129_NEW01/oracle_full"
suite=experiments/r6_t0_r10
"$py" experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract --archive "$d/evidence/r10.tar.zst" --destination "$d/unpacked" --report "$d/verify.json"
cmp "$d/verify.json" "$d/evidence/MANIFEST_RECEIPT.json"
r="$d/unpacked/R6_T0_P1R10_G49R3_20261129_NEW01"
mkdir "$d/wei"
base=https://pmc-oa-opendata.s3.amazonaws.com/PMC12136027.1
for f in PMC12136027.1.xml sciadv.adu1998-f1.jpg sciadv.adu1998-f2.jpg sciadv.adu1998-f3.jpg sciadv.adu1998_sm.pdf; do
  curl -fLsS "$base/$f" -o "$d/wei/$f"
done
"$py" "$suite/wei.py" "$d/wei" "$r9/sources/provider_audit.json" "$d/wei_adjudication.json"
"$py" "$suite/dossier.py" "$d/dossier" ../ARCANA_WORLD_R6_C11A_VERIFY.a7voPe "$r8" "$r9" "$ev/R6_G43_T0_MANTLE_HANDOFF_NEW01"
"$py" "$suite/g49/audit.py" "$r/g49" "$r/g49_csr_mpi" "$oracle" "$d/g49.json"
"$py" "$suite/g49/block_trial.py" "$r/g49/rank_1.txt.petsc" "$oracle" "$d/block.json"
"$py" -m pytest -q -p no:cacheprovider "$suite/test_r10.py" experiments/r6_t0_r9/test_r9.py experiments/r6_t0_r8/test_r8.py experiments/r6_t0_r7/test_r7.py experiments/r6_t0_r6/test_r6.py experiments/r6_t0_r5/test_r5.py experiments/r6_t0_r4/test_r4.py experiments/r6_parallel/test_parallel.py experiments/r6_r3/test_r3.py
```

Per rigenerare gli export con preallocazione CSR su FAIR, eseguire `experiments/r6_t0_r10/g49/run.sh "$d/owner_csr" 1 2 4 8`. L'archivio conserva il run storico R10 a un rank con inserimento ordinato e i tre run CSR, con lo stesso operatore riprodotto bit per bit. Il confronto usa l'oracle S5 precedente e la soglia 10⁻¹⁰.
