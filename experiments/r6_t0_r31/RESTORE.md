# Ripristino ARCANA R31

La radice è `R6_T0_P1R31_20261212_NEW01`. Il FAIR completo è in custodia locale.

| Custodia | File | SHA256 manifesto | SHA256 archivio |
| --- | ---: | --- | --- |
| GitHub | 19 | 9e807ecd2d35a9cf70ff97db0a32b5b5b4c3d57f0da4bfef7ac78e46168d60b3 | 7b16e8ac52d97c5a9cae0439559e1d67d9eb94ff249971cbbcc6c41ebb493d12 |
| FAIR | 637 | 4a2a3401e09c4e8be71f8e266bc1dad17c08c5eca3db71c4f7b8b7f0bb945c34 | c86fdc0a7da629012dbedab793579873d959ce23034e09d5e22c14f50aa9d35a |

Clonare il branch `evidence/r6-t0-p1r31-20261212-new01` con `GIT_LFS_SKIP_SMUDGE=1`. Inizializzare Git LFS localmente con una cache oggetti vuota. Eseguire `git lfs pull`, `git lfs fsck` e `sha256sum -c SHA256SUMS`.

Estrarre l’archivio in una directory nuova con `experiments/r6_thermo_provider_pilot_v1/arcana_g47_archive.py extract`. Confrontare l’inventario con `MANIFEST_RECEIPT.json`, quindi eseguire `experiments/r6_t0_r31/verify.py` sulla radice. Il replay FAIR usa lo stesso verificatore con `--replay`, i parent sigillati R22, R25, R29 e R30 e il runtime d’analisi vincolato. Il replay opera sugli artefatti salvati.
