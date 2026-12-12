# Ripristino ARCANA R30

La radice dei due archivi è R6_T0_P1R30_20261212_NEW01. Il FAIR completo rimane nella custodia locale.

| Custodia | File | SHA256 manifesto | SHA256 archivio |
| --- | ---: | --- | --- |
| FAIR | 797 | f003c742e3208685eb45571e741fae09d57717e731e25307e95d763e1b157b33 | ef670c9f25fe153bf9d92bc52ef5bc8dd5b3cc2c678708f58508f5715e95d326 |
| GitHub | 20 | dff5e1c2674635398a8893aa10f6b0727158df08de79c4711da07f168bbaa69d | 342ca7d9f391f72c0c0404ca700c4a598c931011bd56705b687b7ecc85e3f2a9 |

Clonare il branch evidence/r6-t0-p1r30-20261212-new01 con GIT_LFS_SKIP_SMUDGE=1. Inizializzare Git LFS localmente e verificare che la cache oggetti sia vuota prima di git lfs pull. Eseguire git lfs fsck e SHA256SUMS. Estrarre con arcana_g47_archive.py in una directory nuova. Usare experiments/r6_t0_r30/verify.py e l’opzione --fair per le query native. Il replay FAIR usa i riferimenti R29 e SOURCE esistenti, con SHA originali e senza rilanciare provider.
 [Commit scientifico](https://github.com/siegmound/ARCANA_WORLD/commit/edb69c100a8b1556832b264c037f78b350b6edd0) · [Evidenza Git LFS](https://github.com/siegmound/ARCANA_WORLD/tree/e00568e94581f2c13caa19df58d611c3b9e1c35a)
