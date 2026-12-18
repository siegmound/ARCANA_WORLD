# Ripristino ARCANA R34

Clonare il branch `evidence/r6-t0-p1r34-20261218-new01` con `GIT_LFS_SKIP_SMUDGE=1` e una cache LFS appena creata. Verificare che sia vuota prima di `git lfs pull`. Eseguire `git lfs fsck` e `sha256sum -c SHA256SUMS`.

Dalla radice del commit scientifico, con il runtime di analisi ARCANA e i parent sigillati disponibili:

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH="$PWD/experiments/r6_t0_r34:$PWD/experiments/r6_t0_r31:$PWD/experiments/r6_thermo_provider_pilot_v1:$PWD/src:$PWD"

python experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract \
  --archive /path/to/clone/r34.tar.zst --destination /path/to/new/extract \
  --report /path/to/new-inventory.json

python experiments/r6_t0_r34/verify_r34.py \
  /path/to/new/extract/R6_T0_P1R34_20261218_NEW01
```

Confrontare il report d'inventario con `MANIFEST_RECEIPT.json` del clone. Per ricalcolare i rapporti offline aggiungere `--replay /path/to/new/replay`. Il ricalcolo usa i parent sigillati, gli input SOURCE/PRE e il runtime NumPy/SciPy. Aggiungere `--raw /path/to/restored/FAIR/R6_T0_P1R34_20261218_NEW01` per ricostruire anche le adjudication ASPECT, MOM6 e Fortran dalle osservazioni conservate. Le prove native originarie restano nel FAIR locale e il replay legge solo i loro output.

Le 156 regressioni usano gli stessi file R33/R32 registrati in `regression.json`. Le 44 storie ereditate sono verificate sui parent locali. Il receipt scientifico vincola i due archivi e il ripristino remoto.
